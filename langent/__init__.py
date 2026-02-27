"""
Langent - AI Agent 项目生成器

一个用于快速创建基于 LangGraph 和 LangChain 的 AI Agent 项目的脚手架工具。
"""

__version__ = "0.1.0"
__author__ = "Langent Team"

from langent.config import ProjectConfig, LangentConfig
from langent.exceptions import (
    LangentError,
    ConfigError,
    ValidationError,
    TemplateError,
    FileOperationError,
    ProjectExistsError,
    InvalidInputError,
    DependencyError,
)
from langent.validators import (
    validate_config,
    validate_and_raise,
    validate_project_slug,
    validate_project_name,
    validate_output_path,
)
from langent.utils import (
    slugify,
    ensure_directory,
    print_success,
    print_error,
    print_warning,
    print_info,
)

__all__ = [
    # 版本
    "__version__",
    # 配置
    "ProjectConfig",
    "LangentConfig",
    # 异常
    "LangentError",
    "ConfigError",
    "ValidationError",
    "TemplateError",
    "FileOperationError",
    "ProjectExistsError",
    "InvalidInputError",
    "DependencyError",
    # 验证器
    "validate_config",
    "validate_and_raise",
    "validate_project_slug",
    "validate_project_name",
    "validate_output_path",
    # 工具函数
    "slugify",
    "ensure_directory",
    "print_success",
    "print_error",
    "print_warning",
    "print_info",
]
