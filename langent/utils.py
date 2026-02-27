"""
脚手架工具函数

提供各种辅助工具函数。
"""

import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from langent.exceptions import FileOperationError


def slugify(text: str, max_length: int = 50) -> str:
    """
    将文本转换为 URL/文件名友好的格式

    Args:
        text: 输入文本
        max_length: 最大长度

    Returns:
        转换后的 slug
    """
    # 转换为小写
    text = text.lower()

    # 替换空格和特殊字符为连字符
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = text.strip("-")

    # 限制长度
    if len(text) > max_length:
        text = text[:max_length].rstrip("-")

    return text or "unknown"


def ensure_directory(path: Path) -> Path:
    """
    确保目录存在，不存在则创建

    Args:
        path: 目录路径

    Returns:
        目录路径
    """
    path.mkdir(parents=True, exist_ok=True)
    return path


def copy_file(src: Path, dst: Path, content: str = None) -> None:
    """
    复制文件或写入内容

    Args:
        src: 源文件路径
        dst: 目标文件路径
        content: 如果提供，则写入内容而不是复制
    """
    ensure_directory(dst.parent)

    if content is not None:
        dst.write_text(content, encoding="utf-8")
    else:
        shutil.copy2(src, dst)


def render_string(template: str, variables: Dict[str, Any]) -> str:
    """
    简单的字符串模板渲染

    Args:
        template: 模板字符串
        variables: 变量字典

    Returns:
        渲染后的字符串
    """
    result = template

    # 支持 ${var} 和 {{ var }} 两种格式
    for key, value in variables.items():
        # ${var} 格式
        result = result.replace(f"${{{key}}}", str(value))
        # {{ var }} 格式
        result = result.replace(f"{{{{ {key} }}}}", str(value))
        result = result.replace(f"{{{{ {key} }}}}", str(value))

    return result


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小

    Args:
        size_bytes: 字节数

    Returns:
        格式化后的大小字符串
    """
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def get_current_year() -> int:
    """获取当前年份"""
    return datetime.now().year


def validate_python_module_name(name: str) -> bool:
    """
    验证是否是有效的 Python 模块名

    Args:
        name: 模块名

    Returns:
        是否有效
    """
    return bool(re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", name))


def safe_filename(filename: str) -> str:
    """
    将文件名转换为安全的格式

    Args:
        filename: 原始文件名

    Returns:
        安全的文件名
    """
    # 移除或替换不安全的字符
    filename = re.sub(r'[<>:"/\\|?*]', "", filename)
    filename = filename.strip()
    return filename or "file"


def count_lines(file_path: Path) -> int:
    """
    统计文件行数

    Args:
        file_path: 文件路径

    Returns:
        行数
    """
    try:
        return len(file_path.read_text(encoding="utf-8").splitlines())
    except Exception:
        return 0


def get_file_extension(file_path: Path) -> str:
    """
    获取文件扩展名

    Args:
        file_path: 文件路径

    Returns:
        扩展名（包含点号）
    """
    return file_path.suffix


def is_binary_file(file_path: Path) -> bool:
    """
    判断是否是二进制文件

    Args:
        file_path: 文件路径

    Returns:
        是否是二进制文件
    """
    # 常见二进制扩展名
    binary_extensions = {
        ".pyc", ".pyo", ".pyd", ".so", ".dll", ".dylib",
        ".exe", ".bin", ".dat", ".db", ".sqlite",
        ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico",
        ".pdf", ".zip", ".tar", ".gz", ".bz2", ".7z", ".rar",
        ".woff", ".woff2", ".ttf", ".eot",
    }
    return file_path.suffix.lower() in binary_extensions


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """
    合并多个字典

    Args:
        *dicts: 多个字典

    Returns:
        合并后的字典
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result


def flatten_dict(d: Dict[str, Any], parent_key: str = "", sep: str = "_") -> Dict[str, Any]:
    """
    展平嵌套字典

    Args:
        d: 字典
        parent_key: 父键名
        sep: 分隔符

    Returns:
        展平后的字典
    """
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)


def resolve_env_vars(value: str) -> str:
    """
    解析环境变量

    Args:
        value: 包含环境变量的字符串

    Returns:
        解析后的字符串
    """
    if isinstance(value, str):
        # 支持 ${VAR} 和 $VAR 两种格式
        pattern = r'\$\{([^}]+)}|\$([a-zA-Z_][a-zA-Z0-9_]*)'
        matches = list(re.finditer(pattern, value))

        for match in reversed(matches):
            var_name = match.group(1) or match.group(2)
            env_value = os.getenv(var_name, "")
            value = value[:match.start()] + env_value + value[match.end():]

    return value


def get_git_user_info() -> Dict[str, str]:
    """
    获取 Git 用户信息

    Returns:
        包含 name 和 email 的字典
    """
    info = {"name": "", "email": ""}

    try:
        import subprocess
        # 获取用户名
        result = subprocess.run(
            ["git", "config", "user.name"],
            capture_output=True,
            text=True,
            timeout=1
        )
        if result.returncode == 0:
            info["name"] = result.stdout.strip()

        # 获取邮箱
        result = subprocess.run(
            ["git", "config", "user.email"],
            capture_output=True,
            text=True,
            timeout=1
        )
        if result.returncode == 0:
            info["email"] = result.stdout.strip()
    except Exception:
        pass

    return info


def create_progress_bar(total: int, description: str = ""):  # type: ignore
    """
    创建进度条（如果可用）

    Args:
        total: 总数
        description: 描述

    Returns:
        进度条对象或 None
    """
    try:
        from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn

        class ProgressBar:
            def __init__(self, total: int, description: str):
                self.progress = Progress(
                    TextColumn("[progress.description]{task.description}"),
                    BarColumn(),
                    TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                    TimeRemainingColumn(),
                )
                self.task_id = None
                self.total = total
                self.description = description
                self.started = False

            def start(self):
                self.progress.start()
                self.task_id = self.progress.add_task(self.description, total=self.total)
                self.started = True

            def update(self, n: int = 1):
                if self.started and self.task_id is not None:
                    self.progress.update(self.task_id, advance=n)

            def finish(self):
                if self.started:
                    self.progress.stop()

        return ProgressBar(total, description)
    except ImportError:
        return None


def print_success(message: str) -> None:
    """打印成功消息"""
    try:
        from rich.console import Console
        console = Console()
        console.print(f"[green]✓[/green] {message}")
    except ImportError:
        print(f"✓ {message}")


def print_error(message: str) -> None:
    """打印错误消息"""
    try:
        from rich.console import Console
        console = Console()
        console.print(f"[red]✗[/red] {message}")
    except ImportError:
        print(f"✗ {message}")


def print_warning(message: str) -> None:
    """打印警告消息"""
    try:
        from rich.console import Console
        console = Console()
        console.print(f"[yellow]⚠[/yellow] {message}")
    except ImportError:
        print(f"⚠ {message}")


def print_info(message: str) -> None:
    """打印信息消息"""
    try:
        from rich.console import Console
        console = Console()
        console.print(f"[blue]ℹ[/blue] {message}")
    except ImportError:
        print(f"ℹ {message}")
