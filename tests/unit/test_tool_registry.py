"""
工具注册中心单元测试

测试ToolRegistry的核心功能:
- 工具注册
- 工具查询
- 工具执行
- OpenAI格式转换
"""

import pytest
from src.tools import tool_registry, ToolRegistry
from src.tools.base import ToolMetadata


def test_singleton_pattern():
    """测试单例模式: 多次实例化应该返回同一个对象"""
    registry1 = ToolRegistry()
    registry2 = ToolRegistry()
    assert registry1 is registry2


def test_register_tool():
    """测试工具注册功能"""
    registry = ToolRegistry()
    registry.clear()  # 清空之前的工具
    
    # 创建测试工具
    def dummy_tool(x: int) -> int:
        return x * 2
    
    tool_meta = ToolMetadata(
        name="dummy_tool",
        description="测试工具",
        parameters={
            "type": "object",
            "properties": {
                "x": {"type": "integer"}
            },
            "required": ["x"]
        },
        func=dummy_tool
    )
    
    # 注册工具
    registry.register(tool_meta)
    
    # 验证工具已注册
    assert "dummy_tool" in registry.list_tools()
    assert registry.get_tool("dummy_tool") is not None


def test_register_duplicate_tool():
    """测试重复注册工具应该抛出异常"""
    registry = ToolRegistry()
    registry.clear()
    
    def dummy_tool():
        return "test"
    
    tool_meta = ToolMetadata(
        name="duplicate_tool",
        description="重复工具",
        parameters={},
        func=dummy_tool
    )
    
    # 第一次注册应该成功
    registry.register(tool_meta)
    
    # 第二次注册应该失败(override=False)
    with pytest.raises(ValueError):
        registry.register(tool_meta, override=False)
    
    # 使用override=True应该成功
    registry.register(tool_meta, override=True)


def test_get_openai_tools():
    """测试OpenAI格式转换"""
    registry = ToolRegistry()
    registry.clear()
    
    def test_func(city: str) -> dict:
        return {"city": city}
    
    tool_meta = ToolMetadata(
        name="get_weather",
        description="获取天气",
        parameters={
            "type": "object",
            "properties": {
                "city": {"type": "string"}
            },
            "required": ["city"]
        },
        func=test_func
    )
    
    registry.register(tool_meta)
    
    # 获取OpenAI格式
    openai_tools = registry.get_openai_tools()
    
    assert len(openai_tools) == 1
    assert openai_tools[0]["type"] == "function"
    assert openai_tools[0]["function"]["name"] == "get_weather"
    assert openai_tools[0]["function"]["description"] == "获取天气"


def test_execute_tool_success():
    """测试成功执行工具"""
    registry = ToolRegistry()
    registry.clear()
    
    def add_numbers(a: int, b: int) -> int:
        return a + b
    
    tool_meta = ToolMetadata(
        name="add",
        description="加法工具",
        parameters={},
        func=add_numbers
    )
    
    registry.register(tool_meta)
    
    # 执行工具
    result = registry.execute("add", {"a": 3, "b": 5})
    
    assert result["success"] is True
    assert result["result"] == 8
    assert result["error"] is None


def test_execute_tool_not_found():
    """测试执行不存在的工具"""
    registry = ToolRegistry()
    registry.clear()
    
    result = registry.execute("non_existent_tool", {})
    
    assert result["success"] is False
    assert "不存在" in result["error"]


def test_execute_tool_with_error():
    """测试工具执行时抛出异常"""
    registry = ToolRegistry()
    registry.clear()
    
    def error_tool():
        raise ValueError("故意抛出的错误")
    
    tool_meta = ToolMetadata(
        name="error_tool",
        description="会抛出错误的工具",
        parameters={},
        func=error_tool
    )
    
    registry.register(tool_meta)
    
    result = registry.execute("error_tool", {})
    
    assert result["success"] is False
    assert "故意抛出的错误" in result["error"]


def test_unregister_tool():
    """测试注销工具"""
    registry = ToolRegistry()
    registry.clear()
    
    def dummy_tool():
        return "test"
    
    tool_meta = ToolMetadata(
        name="to_unregister",
        description="待注销的工具",
        parameters={},
        func=dummy_tool
    )
    
    registry.register(tool_meta)
    assert "to_unregister" in registry.list_tools()
    
    # 注销工具
    result = registry.unregister("to_unregister")
    assert result is True
    assert "to_unregister" not in registry.list_tools()
    
    # 再次注销不存在的工具
    result = registry.unregister("to_unregister")
    assert result is False
