"""
脚手架命令行接口

使用 Click 实现的命令行工具。
"""

import json
import sys
from pathlib import Path
from typing import Optional

import click
import questionary
from rich.console import Console
from rich.table import Table

from langent import __version__
from langent.config import ProjectConfig, LangentConfig
from langent.generator import TemplateGenerator, generate_project
from langent.validators import (
    validate_and_raise,
    validate_config,
    validate_output_path,
)
from langent.utils import (
    get_git_user_info,
    slugify,
    print_success,
    print_error,
    print_warning,
    print_info,
)

console = Console()


class Style:
    """样式配置"""
    HEADER = "bold cyan"
    KEY = "bold yellow"
    VALUE = "green"
    ERROR = "bold red"
    WARNING = "bold yellow"
    INFO = "bold blue"


@click.group()
@click.version_option(version=__version__)
def cli() -> None:
    """
    Langent - AI Agent 项目脚手架工具

    快速创建基于 LangGraph 和 LangChain 的 AI Agent 项目。
    """
    pass


@cli.command()
@click.option(
    "--config", "-c",
    type=click.Path(exists=True),
    help="从配置文件创建项目",
)
@click.option(
    "--output", "-o",
    type=click.Path(),
    help="输出目录",
)
@click.option(
    "--overwrite",
    is_flag=True,
    help="覆盖已存在的文件",
)
@click.option(
    "--interactive", "-i",
    is_flag=True,
    default=True,
    help="交互式输入配置",
)
@click.option(
    "--name",
    help="项目名称",
)
@click.option(
    "--slug",
    help="项目标识",
)
@click.option(
    "--description", "-d",
    help="项目描述",
)
@click.option(
    "--author", "-a",
    help="作者名称",
)
@click.option(
    "--email",
    help="作者邮箱",
)
@click.option(
    "--port", "-p",
    type=int,
    help="HTTP 服务端口",
)
@click.option(
    "--docker",
    is_flag=True,
    help="启用 Docker 支持",
)
@click.option(
    "--python-version",
    default=None,
    help="Python 版本 (默认: 3.12，交互模式下会询问)",
)
def create(
    config: Optional[str],
    output: Optional[str],
    overwrite: bool,
    interactive: bool,
    name: Optional[str],
    slug: Optional[str],
    description: Optional[str],
    author: Optional[str],
    email: Optional[str],
    port: Optional[int],
    docker: bool,
    python_version: Optional[str],
) -> None:
    """
    创建新项目

    如果不指定任何选项，将进入交互模式。
    """
    try:
        # 初始化 parent_dir 为 None
        parent_dir = None

        # 从配置文件加载
        if config:
            project_config = ProjectConfig.from_file(config)
            # 命令行参数可以覆盖配置文件
            _apply_cli_overrides(
                project_config,
                name, slug, description, author, email, port, docker, python_version
            )
        else:
            # 收集配置
            project_config, parent_dir = _collect_config(
                interactive,
                name, slug, description, author, email, port, docker, python_version,
                output  # 传递 -o 参数作为父目录
            )

        # 验证配置
        errors = validate_config(project_config)
        if errors:
            print_error("配置验证失败:")
            for error in errors:
                console.print(f"  - {error}", style=Style.ERROR)
            sys.exit(1)

        # 确定输出目录
        # 如果指定了父目录，项目生成在 父目录/project_slug/ 下
        # 否则使用 -o 指定的完整路径或默认当前目录/project_slug/
        if parent_dir:
            output_dir = Path(parent_dir) / project_config.project_slug
        elif output:
            output_dir = Path(output)
        else:
            output_dir = Path.cwd() / project_config.project_slug

        # 验证输出路径
        path_errors = validate_output_path(str(output_dir), overwrite)
        if path_errors:
            print_error("输出路径验证失败:")
            for error in path_errors:
                console.print(f"  - {error}", style=Style.ERROR)
            sys.exit(1)

        # 显示配置摘要
        _display_config_summary(project_config, output_dir)

        # 确认
        if not overwrite and output_dir.exists():
            if not click.confirm(f"目录 {output_dir} 已存在，是否继续？"):
                sys.exit(0)

        # 生成项目
        print_info("正在生成项目...")
        generate_project(
            config=project_config,
            output_dir=output_dir,
            overwrite=overwrite,
        )

        # 显示后续步骤
        _display_next_steps(project_config, output_dir)

    except KeyboardInterrupt:
        print_warning("\n操作已取消")
        sys.exit(0)
    except Exception as e:
        print_error(f"创建项目失败: {e}")
        sys.exit(1)


@cli.command()
@click.argument("config_file", type=click.Path(exists=True))
def validate(config_file: str) -> None:
    """
    验证配置文件

    示例: langent validate config.json
    """
    try:
        config = ProjectConfig.from_file(config_file)
        errors = validate_config(config)

        if errors:
            console.print("配置验证失败:", style=Style.ERROR)
            for error in errors:
                console.print(f"  - {error}", style=Style.ERROR)
            sys.exit(1)
        else:
            print_success("配置验证通过")
            _display_config_summary(config)

    except Exception as e:
        print_error(f"验证失败: {e}")
        sys.exit(1)


@cli.command("list")
def list_templates() -> None:
    """
    列出所有可用的模板
    """
    scaffold_config = LangentConfig()
    templates = scaffold_config.list_templates()

    if not templates:
        print_warning("没有找到模板")
        return

    table = Table(title="可用模板")
    table.add_column("模板路径", style=Style.KEY)
    table.add_column("类型", style=Style.VALUE)

    for template in templates:
        file_type = "配置" if template.endswith(".json.jinja2") else "代码"
        table.add_row(template, file_type)

    console.print(table)


@cli.command()
def info() -> None:
    """
    显示脚手架信息
    """
    table = Table(title="Langent 信息")
    table.add_column("项目", style=Style.KEY)
    table.add_column("值", style=Style.VALUE)

    table.add_row("版本", __version__)
    table.add_row("模板目录", str(LangentConfig().template_dir))
    table.add_row("示例目录", str(LangentConfig().examples_dir))

    console.print(table)


def _apply_cli_overrides(
    config: ProjectConfig,
    name: Optional[str],
    slug: Optional[str],
    description: Optional[str],
    author: Optional[str],
    email: Optional[str],
    port: Optional[int],
    docker: bool,
    python_version: Optional[str],
) -> None:
    """应用命令行参数覆盖配置"""
    if name:
        config.project_name = name
    if slug:
        config.project_slug = slug
    if description is not None:
        config.project_desc = description
    if author is not None:
        config.author = author
    if email is not None:
        config.email = email
    if port is not None:
        config.http_port = port
    if docker:
        config.enable_docker = True
    if python_version:
        config.python_version = python_version


def _collect_config(
    interactive: bool,
    name: Optional[str],
    slug: Optional[str],
    description: Optional[str],
    author: Optional[str],
    email: Optional[str],
    port: Optional[int],
    docker: bool,
    python_version: Optional[str] = None,
    output_parent: Optional[str] = None,
) -> tuple[ProjectConfig, Optional[str]]:
    """收集项目配置

    Returns:
        tuple: (ProjectConfig, output_parent_dir) 输出父目录（如果指定）
    """

    # 获取 Git 用户信息作为默认值
    git_info = get_git_user_info()
    default_author = author or git_info.get("name", "")
    default_email = email or git_info.get("email", "")

    # 用于存储输出父目录
    parent_dir = output_parent

    if interactive and not all([name, slug]):
        # 交互式输入
        console.print("\n[bold cyan]欢迎使用 Langent - AI Agent 项目生成器[/bold cyan]\n")

        # 项目名称
        if not name:
            name = questionary.text(
                "项目名称:",
                default="My Agent",
                validate=lambda x: len(x) > 0 or "项目名称不能为空"
            ).ask()

        # 项目标识
        if not slug:
            slug = questionary.text(
                "项目标识:",
                default=slugify(name),
                validate=lambda x: len(x) > 0 or "项目标识不能为空"
            ).ask()

        # 描述
        description = questionary.text("项目描述 (可选):").ask() or ""

        # 作者
        if not author:
            author = questionary.text("作者 (可选):", default=default_author).ask() or ""

        # 邮箱
        if not email:
            email = questionary.text("邮箱 (可选):", default=default_email).ask() or ""

        # 端口
        if not port:
            port_input = questionary.text("HTTP 端口:", default="8000").ask() or "8000"
            port = int(port_input)

        # Docker 支持
        enable_docker = docker
        if not enable_docker:
            enable_docker = questionary.confirm("是否要启用 Docker 支持?", default=False).ask()

        # Python 版本
        if not python_version:
            python_version = questionary.text(
                "Python 版本:",
                default="3.12",
                validate=lambda x: len(x) > 0 or "Python 版本不能为空"
            ).ask()

        # 输出目录
        if not parent_dir:
            use_custom_dir = questionary.confirm(
                "是否指定项目父目录? (默认: 当前目录)",
                default=False
            ).ask()
            if use_custom_dir:
                parent_dir = questionary.text(
                    "项目父目录 (项目将生成在此目录下):",
                    default=".",
                ).ask() or None

        return ProjectConfig(
            project_name=name,
            project_slug=slug,
            project_desc=description,
            author=author,
            email=email,
            http_port=port,
            enable_docker=enable_docker,
            python_version=python_version or "3.12",
        ), parent_dir
    else:
        # 使用命令行参数或默认值
        return ProjectConfig(
            project_name=name or "My Agent",
            project_slug=slug or slugify(name or "my_agent"),
            project_desc=description or "",
            author=author or default_author,
            email=email or default_email,
            http_port=port or 8000,
            enable_docker=docker,
            python_version=python_version or "3.12",
        ), parent_dir


def _display_config_summary(config: ProjectConfig, output_dir: Path = None) -> None:
    """显示配置摘要"""
    table = Table(title="项目配置")
    table.add_column("配置项", style=Style.KEY)
    table.add_column("值", style=Style.VALUE)

    table.add_row("项目名称", config.project_name)
    table.add_row("项目标识", config.project_slug)
    table.add_row("项目类型", "Agent")
    if config.project_desc:
        table.add_row("描述", config.project_desc)
    if config.author:
        table.add_row("作者", config.author)
    if config.email:
        table.add_row("邮箱", config.email)
    table.add_row("端口", str(config.http_port))
    table.add_row("Python 版本", config.python_version)
    if output_dir:
        table.add_row("输出目录", str(output_dir))

    console.print(table)


def _display_next_steps(config: ProjectConfig, output_dir: Path) -> None:
    """显示后续步骤"""
    console.print("\n[bold cyan]后续步骤:[/bold cyan]\n")

    steps = [
        f"1. 进入项目目录: [bold]cd {output_dir}[/bold]",
        f"2. 安装依赖: [bold]uv sync[/bold]",
        f"3. 配置 Agent: 编辑 [bold]config/llm/agents/default.json[/bold] 设置 LLM 提供商和模型",
        f"4. 配置环境变量 (编辑 .env 文件)",
        f"5. 运行项目: [bold]uv run python src/main.py -m flow[/bold]",
        f"   或使用脚本: [bold]bash scripts/local_run.sh -m flow[/bold]",
        f"6. 启动 HTTP 服务: [bold]uv run python src/main.py -m http -p {config.http_port}[/bold]",
        f"   或使用脚本: [bold]bash scripts/http_run.sh -p {config.http_port}[/bold]",
    ]

    # 如果启用 Docker，添加 Docker 相关步骤
    if config.enable_docker:
        steps.extend([
            f"7. 构建 Docker 镜像: [bold]docker build -t {config.project_slug} .[/bold]",
            f"8. 运行 Docker 容器: [bold]docker compose up -d[/bold]",
        ])

    for step in steps:
        console.print(step)

    console.print()


def main() -> None:
    """主入口"""
    cli()


if __name__ == "__main__":
    main()
