"""
LLM 异常类定义

定义与 OpenAI API 交互时可能出现的异常

作者: AI Agent Learning Project
日期: 2026-03-23
"""


class LLMException(Exception):
    """LLM 相关异常的基类"""
    pass


class APIConnectionError(LLMException):
    """API 连接错误"""
    def __init__(self, message: str = "无法连接到 OpenAI API"):
        self.message = message
        super().__init__(self.message)


class AuthenticationError(LLMException):
    """API 认证错误"""
    def __init__(self, message: str = "API Key 无效或已过期"):
        self.message = message
        super().__init__(self.message)


class RateLimitError(LLMException):
    """速率限制错误"""
    def __init__(self, message: str = "API 调用频率超限"):
        self.message = message
        super().__init__(self.message)


class ModelNotFoundError(LLMException):
    """模型不存在错误"""
    def __init__(self, model: str):
        self.message = f"模型 '{model}' 不存在或无权限访问"
        super().__init__(self.message)


class TokenLimitError(LLMException):
    """Token 超限错误"""
    def __init__(self, message: str = "输入 Token 数量超过模型限制"):
        self.message = message
        super().__init__(self.message)
