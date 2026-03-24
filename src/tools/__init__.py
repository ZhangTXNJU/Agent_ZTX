"""
工具模块

提供工具注册和管理的核心功能
"""

from .base import BaseTool, ToolMetadata, tool
from .registry import ToolRegistry

# 创建全局工具注册中心实例
tool_registry = ToolRegistry()

__all__ = [
    "BaseTool",
    "ToolMetadata",
    "tool",
    "ToolRegistry",
    "tool_registry",
]
