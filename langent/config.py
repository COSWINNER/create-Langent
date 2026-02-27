"""
脚手架配置管理

定义项目配置数据类和配置加载器。
"""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Any

from langent.exceptions import ConfigError


@dataclass
class ProjectConfig:
    """项目配置数据类"""

    # 基本信息
    project_name: str = "My Agent"
    project_slug: str = "my_agent"
    project_desc: str = ""
    author: str = ""
    email: str = ""
    year: int = 2026

    # LLM 配置
    llm_provider: str = "openai"  # openai | anthropic | doubao | deepseek
    model_name: str = "gpt-4o-mini"
    default_agent_name: str = "default"  # 默认 Agent 名称
    temperature: float = 0.7
    max_tokens: int = 10000
    timeout: int = 600

    # HTTP 配置
    http_port: int = 8000

    # 系统提示词
    system_prompt: str = "You are a helpful AI assistant."

    # 工具列表
    tools: List[str] = field(default_factory=list)

    # Docker 配置
    enable_docker: bool = False
    docker_image_name: str = ""
    docker_container_name: str = ""

    # Python 版本配置
    python_version: str = "3.12"

    # 额外配置
    extra: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "project_name": self.project_name,
            "project_slug": self.project_slug,
            "project_desc": self.project_desc,
            "author": self.author,
            "email": self.email,
            "year": self.year,
            "llm_provider": self.llm_provider,
            "model_name": self.model_name,
            "default_agent_name": self.default_agent_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "timeout": self.timeout,
            "http_port": self.http_port,
            "system_prompt": self.system_prompt,
            "tools": self.tools,
            "enable_docker": self.enable_docker,
            "docker_image_name": self.docker_image_name,
            "docker_container_name": self.docker_container_name,
            "python_version": self.python_version,
            "extra": self.extra,
        }

    def to_template_vars(self) -> Dict[str, Any]:
        """转换为模板变量"""
        vars_dict = self.to_dict()

        # 添加派生变量
        vars_dict.update({
            "PROJECT_NAME": self.project_name,
            "PROJECT_SLUG": self.project_slug,
            "PROJECT_DESC": self.project_desc,
            "AUTHOR": self.author,
            "EMAIL": self.email,
            "YEAR": self.year,
            "LLM_PROVIDER": self.llm_provider,
            "MODEL_NAME": self.model_name,
            "DEFAULT_AGENT_NAME": self.default_agent_name,
            "TEMPERATURE": self.temperature,
            "MAX_TOKENS": self.max_tokens,
            "TIMEOUT": self.timeout,
            "HTTP_PORT": self.http_port,
            "SYSTEM_PROMPT": self.system_prompt,
        })

        # Docker 配置
        if self.enable_docker:
            vars_dict["ENABLE_DOCKER"] = True
            image_name = self.docker_image_name or f"{self.project_slug.lower()}:latest"
            container_name = self.docker_container_name or self.project_slug.lower()
            vars_dict["DOCKER_IMAGE_NAME"] = image_name
            vars_dict["DOCKER_CONTAINER_NAME"] = container_name
        else:
            vars_dict["ENABLE_DOCKER"] = False
            vars_dict["DOCKER_IMAGE_NAME"] = f"{self.project_slug.lower()}:latest"
            vars_dict["DOCKER_CONTAINER_NAME"] = self.project_slug.lower()

        # Python 版本配置
        vars_dict["PYTHON_VERSION"] = self.python_version
        vars_dict["python_version"] = self.python_version

        return vars_dict

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProjectConfig":
        """从字典创建配置"""
        # 处理字段名映射（支持多种命名风格）
        field_map = {
            "name": "project_name",
            "slug": "project_slug",
            "description": "project_desc",
            "provider": "llm_provider",
            "model": "model_name",
            "type": "project_type",  # 忽略，仅兼容
        }

        processed_data = {}
        for key, value in data.items():
            mapped_key = field_map.get(key, key)
            if mapped_key == "project_type":
                continue  # 忽略 project_type
            if mapped_key in {
                "project_name", "project_slug", "project_desc", "author",
                "email", "year", "llm_provider", "model_name", "default_agent_name",
                "temperature", "max_tokens", "timeout", "http_port",
                "system_prompt", "tools", "enable_docker",
                "docker_image_name", "docker_container_name", "python_version", "extra"
            }:
                processed_data[mapped_key] = value

        return cls(**processed_data)

    @classmethod
    def from_file(cls, file_path: str | Path) -> "ProjectConfig":
        """从 JSON 文件加载配置"""
        path = Path(file_path)
        if not path.exists():
            raise ConfigError(f"配置文件不存在: {file_path}")

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return cls.from_dict(data)
        except json.JSONDecodeError as e:
            raise ConfigError(f"配置文件 JSON 格式错误: {e}")
        except Exception as e:
            raise ConfigError(f"加载配置文件失败: {e}")

    def save(self, file_path: str | Path) -> None:
        """保存配置到 JSON 文件"""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    def validate(self) -> List[str]:
        """验证配置，返回错误列表"""
        errors = []

        if not self.project_name or not self.project_name.strip():
            errors.append("项目名称不能为空")

        if not self.project_slug or not self.project_slug.strip():
            errors.append("项目标识不能为空")
        else:
            # 验证 slug 格式
            slug = self.project_slug.strip()
            if not slug.replace("_", "").replace("-", "").isalnum():
                errors.append("项目标识只能包含字母、数字、下划线和连字符")


        if self.temperature < 0 or self.temperature > 2:
            errors.append("温度参数必须在 0 到 2 之间")

        if self.max_tokens <= 0:
            errors.append("最大 token 数必须大于 0")

        if self.timeout <= 0:
            errors.append("超时时间必须大于 0")

        if self.http_port <= 0 or self.http_port > 65535:
            errors.append("HTTP 端口必须在 1 到 65535 之间")

        return errors


@dataclass
class LangentConfig:
    """Langent 自身配置"""

    # 模板目录
    template_dir: Path = field(default_factory=lambda: Path(__file__).parent / "templates")

    # 示例配置目录
    examples_dir: Path = field(default_factory=lambda: Path(__file__).parent / "examples")

    # 默认输出目录
    default_output_dir: Path = field(default_factory=lambda: Path.cwd())

    def get_template_path(self, template_name: str) -> Path:
        """获取模板文件路径"""
        return self.template_dir / template_name

    def get_example_path(self, example_name: str) -> Path:
        """获取示例配置文件路径"""
        return self.examples_dir / example_name

    def list_templates(self) -> List[str]:
        """列出所有模板"""
        templates = []
        base_dir = self.template_dir / "base"
        if base_dir.exists():
            for path in base_dir.rglob("*"):
                if path.is_file() and path.suffix in (".jinja2", ".j2"):
                    rel_path = path.relative_to(base_dir)
                    templates.append(str(rel_path))
        return templates

    def list_examples(self) -> List[str]:
        """列出所有示例配置"""
        examples = []
        if self.examples_dir.exists():
            for path in self.examples_dir.glob("*.json"):
                examples.append(path.name)
        return examples
