"""
Web层数据模型

导出所有Pydantic模型供API层使用
"""
from .session import WebSession
from .message import Message, MessageRole

__all__ = ["WebSession", "Message", "MessageRole"]
