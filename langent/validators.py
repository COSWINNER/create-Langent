"""
脚手架输入验证

提供各种输入验证函数。
"""

import re
from pathlib import Path
from typing import Any, List, Optional

from langent.config import ProjectConfig
from langent.exceptions import ValidationError


def validate_project_slug(slug: str) -> List[str]:
    """验证项目标识格式"""
    errors = []

    if not slug or not slug.strip():
        errors.append("项目标识不能为空")
        return errors

    slug = slug.strip()

    if len(slug) < 2:
        errors.append("项目标识至少需要 2 个字符")

    if len(slug) > 50:
        errors.append("项目标识不能超过 50 个字符")

    # 验证只能包含字母、数字、下划线和连字符
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9_-]*[a-zA-Z0-9]$|^[a-zA-Z]$", slug):
        errors.append("项目标识只能包含字母、数字、下划线和连字符，且必须以字母开头")

    # 检查是否是 Python 保留字
    python_keywords = {
        "False", "None", "True", "and", "as", "assert", "async", "await",
        "break", "class", "continue", "def", "del", "elif", "else", "except",
        "finally", "for", "from", "global", "if", "import", "in", "is",
        "lambda", "nonlocal", "not", "or", "pass", "raise", "return",
        "try", "while", "with", "yield"
    }
    if slug in python_keywords:
        errors.append(f"'{slug}' 是 Python 保留字，不能用作项目标识")

    return errors


def validate_project_name(name: str) -> List[str]:
    """验证项目名称"""
    errors = []

    if not name or not name.strip():
        errors.append("项目名称不能为空")
        return errors

    name = name.strip()

    if len(name) < 2:
        errors.append("项目名称至少需要 2 个字符")

    if len(name) > 100:
        errors.append("项目名称不能超过 100 个字符")

    return errors


def validate_model_name(model: str) -> List[str]:
    """验证模型名称"""
    errors = []

    if not model or not model.strip():
        errors.append("模型名称不能为空")
        return errors

    model = model.strip()

    # 常见模型名称列表（可选验证）
    known_models = {
        # OpenAI
        "gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-4", "gpt-3.5-turbo",
        # Anthropic
        "claude-opus-4-20250514", "claude-sonnet-4-20250514",
        # 通用模式
    }

    return errors


def validate_temperature(temperature: float) -> List[str]:
    """验证温度参数"""
    errors = []

    if not isinstance(temperature, (int, float)):
        errors.append("温度参数必须是数字")
        return errors

    if temperature < 0:
        errors.append("温度参数不能为负数")

    if temperature > 2:
        errors.append("温度参数不能大于 2")

    return errors


def validate_max_tokens(tokens: int) -> List[str]:
    """验证最大 tokens"""
    errors = []

    if not isinstance(tokens, int):
        errors.append("最大 tokens 必须是整数")
        return errors

    if tokens <= 0:
        errors.append("最大 tokens 必须大于 0")

    if tokens > 1000000:
        errors.append("最大 tokens 不能超过 1000000")

    return errors


def validate_port(port: int) -> List[str]:
    """验证端口号"""
    errors = []

    if not isinstance(port, int):
        errors.append("端口号必须是整数")
        return errors

    if port < 1:
        errors.append("端口号必须大于 0")

    if port > 65535:
        errors.append("端口号不能超过 65535")

    # 系统保留端口
    if port < 1024:
        errors.append(f"端口号 {port} 是系统保留端口，建议使用 1024 以上的端口")

    return errors


def validate_output_path(path: str, overwrite: bool = False) -> List[str]:
    """验证输出路径"""
    errors = []
    output_path = Path(path)

    if output_path.exists():
        if not overwrite:
            # 检查是否为空目录
            if output_path.is_dir():
                contents = list(output_path.iterdir())
                if contents:
                    errors.append(f"输出目录已存在且不为空: {path}。使用 --overwrite 强制覆盖")
        else:
            if not output_path.is_dir():
                errors.append(f"输出路径存在但不是目录: {path}")
    else:
        # 检查父目录是否存在
        parent = output_path.parent
        if not parent.exists():
            errors.append(f"父目录不存在: {parent}")

    return errors


def validate_email(email: str) -> List[str]:
    """验证邮箱地址"""
    if not email or not email.strip():
        return []  # 邮箱是可选的

    email = email.strip()

    # 简单的邮箱格式验证
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, email):
        return [f"邮箱格式不正确: {email}"]

    return []


def validate_config(config: ProjectConfig) -> List[str]:
    """验证完整配置"""
    all_errors = []

    all_errors.extend(validate_project_name(config.project_name))
    all_errors.extend(validate_project_slug(config.project_slug))
    all_errors.extend(validate_model_name(config.model_name))
    all_errors.extend(validate_temperature(config.temperature))
    all_errors.extend(validate_max_tokens(config.max_tokens))
    all_errors.extend(validate_port(config.http_port))
    all_errors.extend(validate_email(config.email))

    # 添加额外验证
    if config.timeout <= 0:
        all_errors.append("超时时间必须大于 0")

    if config.timeout > 3600:
        all_errors.append("超时时间建议不超过 3600 秒（1小时）")

    return all_errors


def validate_and_raise(config: ProjectConfig) -> None:
    """验证配置，如有错误则抛出异常"""
    errors = validate_config(config)
    if errors:
        raise ValidationError(
            f"配置验证失败:\n" + "\n".join(f"  - {e}" for e in errors)
        )
