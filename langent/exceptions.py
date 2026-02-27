"""
Langent 自定义异常类

定义 Langent 工具使用的所有自定义异常。
"""


class LangentError(Exception):
    """Langent 基础异常类"""

    def __init__(self, message: str, code: str = "LANGENT_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class ConfigError(LangentError):
    """配置相关错误"""

    def __init__(self, message: str):
        super().__init__(message, code="CONFIG_ERROR")


class ValidationError(LangentError):
    """验证相关错误"""

    def __init__(self, message: str, field: str = None):
        self.field = field
        super().__init__(message, code="VALIDATION_ERROR")


class TemplateError(LangentError):
    """模板渲染错误"""

    def __init__(self, message: str, template_name: str = None):
        self.template_name = template_name
        super().__init__(message, code="TEMPLATE_ERROR")


class FileOperationError(LangentError):
    """文件操作错误"""

    def __init__(self, message: str, file_path: str = None):
        self.file_path = file_path
        super().__init__(message, code="FILE_OPERATION_ERROR")


class ProjectExistsError(LangentError):
    """项目已存在错误"""

    def __init__(self, path: str):
        super().__init__(
            f"项目目录已存在: {path}",
            code="PROJECT_EXISTS"
        )
        self.path = path


class InvalidInputError(LangentError):
    """无效输入错误"""

    def __init__(self, message: str):
        super().__init__(message, code="INVALID_INPUT")


class DependencyError(LangentError):
    """依赖相关错误"""

    def __init__(self, message: str):
        super().__init__(message, code="DEPENDENCY_ERROR")
