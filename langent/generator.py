"""
模板生成器核心

使用 Jinja2 渲染模板并生成项目文件。
"""

import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from jinja2 import (
    Environment,
    FileSystemLoader,
    Template,
    StrictUndefined,
    TemplateError,
    TemplateNotFound,
)

from langent.config import ProjectConfig, LangentConfig
from langent.exceptions import TemplateError, FileOperationError
from langent.utils import (
    ensure_directory,
    copy_file,
    print_success,
    print_error,
    print_info,
)


class VariableResolver:
    """模板变量解析器"""

    def __init__(self, config: ProjectConfig):
        self.config = config
        self._vars: Optional[Dict[str, Any]] = None

    @property
    def variables(self) -> Dict[str, Any]:
        """获取所有模板变量"""
        if self._vars is None:
            self._vars = self._build_variables()
        return self._vars

    def _build_variables(self) -> Dict[str, Any]:
        """构建模板变量字典"""
        vars_dict = self.config.to_template_vars()

        # 添加派生变量
        vars_dict.update({
            # 时间相关
            "CURRENT_DATE": self._get_current_date(),
            "CURRENT_DATETIME": self._get_current_datetime(),
            "TIMESTAMP": self._get_timestamp(),

            # 许可证信息
            "LICENSE": self._get_license_text(),

            # 工具相关
            "HAS_TOOLS": len(self.config.tools) > 0,
            "TOOLS_COUNT": len(self.config.tools),
            "TOOLS_LIST": ", ".join(f'"{t}"' for t in self.config.tools),

            # 文件名相关
            "MAIN_FILE": "main.py",
            "AGENT_FILE": "agent.py",
        })

        return vars_dict

    def _get_current_date(self) -> str:
        """获取当前日期"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d")

    def _get_current_datetime(self) -> str:
        """获取当前日期时间"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _get_timestamp(self) -> int:
        """获取时间戳"""
        from datetime import datetime
        return int(datetime.now().timestamp())

    def _get_license_text(self) -> str:
        """获取许可证文本"""
        year = self.config.year
        author = self.config.author or "Author"
        return f"Copyright (c) {year} {author}. All rights reserved."

    def get(self, key: str, default: Any = None) -> Any:
        """获取变量值"""
        return self.variables.get(key, default)

    def resolve(self, text: str) -> str:
        """解析文本中的变量引用"""
        result = text
        for key, value in self.variables.items():
            placeholder = f"${{{key}}}"
            if placeholder in result:
                result = result.replace(placeholder, str(value))
        return result


class FileWriter:
    """文件写入器"""

    def __init__(self, output_dir: Path, overwrite: bool = False, dry_run: bool = False):
        self.output_dir = output_dir
        self.overwrite = overwrite
        self.dry_run = dry_run
        self.created_files: List[Path] = []
        self.skipped_files: List[Path] = []
        self.copied_files: List[Path] = []

    def write(self, relative_path: str, content: str) -> Path:
        """
        写入文件

        Args:
            relative_path: 相对于输出目录的路径
            content: 文件内容

        Returns:
            写入的文件路径
        """
        file_path = self.output_dir / relative_path

        if file_path.exists() and not self.overwrite:
            self.skipped_files.append(file_path)
            return file_path

        if self.dry_run:
            print_info(f"Would create: {file_path}")
            return file_path

        ensure_directory(file_path.parent)
        file_path.write_text(content, encoding="utf-8")
        self.created_files.append(file_path)
        return file_path

    def copy(self, src: Path, relative_path: str) -> Path:
        """
        复制文件

        Args:
            src: 源文件路径
            relative_path: 相对于输出目录的路径

        Returns:
            目标文件路径
        """
        dst = self.output_dir / relative_path

        if dst.exists() and not self.overwrite:
            self.skipped_files.append(dst)
            return dst

        if self.dry_run:
            print_info(f"Would copy: {src} -> {dst}")
            return dst

        ensure_directory(dst.parent)
        shutil.copy2(src, dst)
        self.copied_files.append(dst)
        return dst

    def copy_dir(self, src: Path, relative_path: str = "") -> None:
        """
        复制目录

        Args:
            src: 源目录路径
            relative_path: 相对于输出目录的路径
        """
        dst = self.output_dir / relative_path if relative_path else self.output_dir

        if self.dry_run:
            print_info(f"Would copy directory: {src} -> {dst}")
            return

        for item in src.rglob("*"):
            if item.is_file():
                rel = item.relative_to(src)
                dst_path = dst / rel
                ensure_directory(dst_path.parent)
                shutil.copy2(item, dst_path)
                self.copied_files.append(dst_path)

    def create_directory(self, relative_path: str) -> Path:
        """
        创建目录

        Args:
            relative_path: 相对于输出目录的路径

        Returns:
            创建的目录路径
        """
        dir_path = self.output_dir / relative_path
        ensure_directory(dir_path)
        return dir_path

    def get_summary(self) -> Dict[str, int]:
        """获取执行摘要"""
        return {
            "created": len(self.created_files),
            "copied": len(self.copied_files),
            "skipped": len(self.skipped_files),
        }

    def print_summary(self) -> None:
        """打印执行摘要"""
        summary = self.get_summary()
        print_info(f"创建文件: {summary['created']}")
        print_info(f"复制文件: {summary['copied']}")
        if summary['skipped'] > 0:
            print_info(f"跳过文件: {summary['skipped']} (已存在)")


class TemplateGenerator:
    """模板生成器"""

    # 不需要渲染的文件扩展名
    BINARY_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".woff", ".woff2"}

    # 模板文件扩展名
    TEMPLATE_EXTENSIONS = {".jinja2", ".j2"}

    def __init__(
        self,
        config: ProjectConfig,
        scaffold_config: Optional[LangentConfig] = None,
        output_dir: Optional[Path] = None,
        overwrite: bool = False,
        dry_run: bool = False,
    ):
        self.config = config
        self.scaffold_config = scaffold_config or LangentConfig()
        self.output_dir = output_dir or Path.cwd() / config.project_slug
        self.overwrite = overwrite
        self.dry_run = dry_run

        self.resolver = VariableResolver(config)
        self.writer = FileWriter(self.output_dir, overwrite, dry_run)

        # 设置 Jinja2 环境
        template_dir = self.scaffold_config.template_dir
        self.env = Environment(
            loader=FileSystemLoader(str(template_dir)),
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
        )

        # 添加自定义过滤器
        self._add_filters()

    def _add_filters(self) -> None:
        """添加 Jinja2 自定义过滤器"""

        def snake_case(s: str) -> str:
            """转换为 snake_case"""
            import re
            s = re.sub(r'(?<!^)(?=[A-Z])', '_', s).lower()
            return re.sub(r'[\s-]+', '_', s)

        def camel_case(s: str) -> str:
            """转换为 CamelCase"""
            import re
            parts = re.split(r'[\s_-]+', s)
            return ''.join(word.capitalize() for word in parts)

        def lower_camel_case(s: str) -> str:
            """转换为 lowerCamelCase"""
            import re
            parts = re.split(r'[\s_-]+', s.lower())
            return parts[0] + ''.join(word.capitalize() for word in parts[1:])

        def kebab_case(s: str) -> str:
            """转换为 kebab-case"""
            import re
            return re.sub(r'[\s_]+', '-', s).lower()

        def quote(s: str, quote_type: str = '"') -> str:
            """添加引号"""
            return f"{quote_type}{s}{quote_type}"

        # 注册过滤器
        self.env.filters["snake_case"] = snake_case
        self.env.filters["camel_case"] = camel_case
        self.env.filters["lower_camel_case"] = lower_camel_case
        self.env.filters["kebab_case"] = kebab_case
        self.env.filters["quote"] = quote

    def generate(self) -> None:
        """生成项目"""
        print_info(f"生成项目: {self.config.project_name}")
        print_info(f"输出目录: {self.output_dir}")

        # 检查输出目录
        if self.output_dir.exists():
            if not self.overwrite:
                raise FileOperationError(
                    f"输出目录已存在: {self.output_dir}。使用 --overwrite 强制覆盖"
                )

        # 生成基础模板
        self._generate_base_templates()

        # 复制通用文件
        self._copy_common_files()

        # 打印摘要
        self.writer.print_summary()

        print_success(f"项目生成完成: {self.output_dir}")

    def _generate_base_templates(self) -> None:
        """生成基础模板文件"""
        base_dir = self.scaffold_config.template_dir / "base"

        if not base_dir.exists():
            print_info("未找到基础模板目录")
            return

        self._render_directory(base_dir, "")

    def _render_directory(self, src_dir: Path, relative_path: str) -> None:
        """
        渲染目录中的所有模板

        Args:
            src_dir: 源目录
            relative_path: 相对路径
        """
        for item in src_dir.iterdir():
            if item.is_dir():
                # 处理子目录
                new_relative = f"{relative_path}/{item.name}" if relative_path else item.name
                self._render_directory(item, new_relative)
            else:
                # 处理文件
                self._render_file(item, relative_path)

    def _render_file(self, src_file: Path, relative_path: str) -> None:
        """
        渲染单个文件

        Args:
            src_file: 源文件路径
            relative_path: 相对路径
        """
        file_name = src_file.name
        dst_relative = f"{relative_path}/{file_name}" if relative_path else file_name

        # 检查是否是模板文件
        if any(src_file.suffix == ext for ext in self.TEMPLATE_EXTENSIONS):
            # 移除模板扩展名
            dst_relative = dst_relative[:dst_relative.rfind(".")]
            self._render_template(src_file, dst_relative)
        elif src_file.suffix in self.BINARY_EXTENSIONS:
            # 二进制文件直接复制
            self.writer.copy(src_file, dst_relative)
        else:
            # 尝试渲染
            self._render_template(src_file, dst_relative)

    def _render_template(self, src_file: Path, dst_relative: str) -> None:
        """
        渲染模板文件

        Args:
            src_file: 源文件路径
            dst_relative: 目标相对路径
        """
        try:
            # 读取模板内容
            template_str = src_file.read_text(encoding="utf-8")

            # 创建模板
            template = self.env.from_string(template_str)

            # 渲染
            content = template.render(**self.resolver.variables)

            # 写入
            self.writer.write(dst_relative, content)

        except TemplateNotFound as e:
            raise TemplateError(f"模板未找到: {e}")
        except TemplateError as e:
            raise TemplateError(f"模板渲染失败 ({src_file}): {e}")
        except Exception as e:
            raise TemplateError(f"处理模板失败 ({src_file}): {e}")

    def _copy_common_files(self) -> None:
        """复制通用文件（不经过模板渲染）"""
        common_dir = self.scaffold_config.template_dir / "common"

        if not common_dir.exists():
            return

        print_info("复制通用框架文件...")

        # 复制整个 common 目录
        self.writer.copy_dir(common_dir)

    def list_templates(self) -> List[str]:
        """列出所有可用模板"""
        return self.scaffold_config.list_templates()

    def render_string(self, template_str: str) -> str:
        """
        渲染字符串模板

        Args:
            template_str: 模板字符串

        Returns:
            渲染结果
        """
        template = self.env.from_string(template_str)
        return template.render(**self.resolver.variables)


def generate_project(
    config: ProjectConfig,
    output_dir: Optional[Path] = None,
    overwrite: bool = False,
    dry_run: bool = False,
) -> Path:
    """
    生成项目的便捷函数

    Args:
        config: 项目配置
        output_dir: 输出目录
        overwrite: 是否覆盖已存在的文件
        dry_run: 是否只显示将要执行的操作

    Returns:
        生成的项目路径
    """
    generator = TemplateGenerator(
        config=config,
        output_dir=output_dir,
        overwrite=overwrite,
        dry_run=dry_run,
    )
    generator.generate()
    return generator.output_dir
