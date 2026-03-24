"""
Agent数据模型定义

本模块定义Agent执行过程中使用的核心数据结构:
- ToolCall: LLM生成的工具调用请求
- ToolResult: 工具执行后的结果
"""

from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class ToolCall(BaseModel):
    """
    工具调用请求
    
    表示LLM决定调用某个工具时的信息,包含工具名称、参数和调用ID
    这个数据结构映射OpenAI Function Calling API的返回格式
    """
    id: str = Field(description="工具调用的唯一标识符,由LLM生成")
    type: str = Field(default="function", description="调用类型,默认为function")
    function: dict = Field(description="函数调用信息,包含name和arguments")
    
    @property
    def name(self) -> str:
        """获取工具名称"""
        return self.function.get("name", "")
    
    @property
    def arguments(self) -> str:
        """获取工具参数(JSON字符串)"""
        return self.function.get("arguments", "{}")
    
    def __str__(self) -> str:
        return f"ToolCall(id={self.id}, name={self.name})"


class ToolResult(BaseModel):
    """
    工具执行结果
    
    记录工具执行后的状态和返回数据,用于返回给LLM进行下一轮推理
    """
    tool_call_id: str = Field(description="对应的工具调用ID")
    tool_name: str = Field(description="工具名称")
    success: bool = Field(description="是否执行成功")
    result: Any = Field(description="执行结果数据")
    error: Optional[str] = Field(default=None, description="错误信息(如果失败)")
    execution_time: float = Field(description="执行耗时(秒)")
    timestamp: datetime = Field(default_factory=datetime.now, description="执行时间戳")
    
    def to_message(self) -> dict:
        """
        转换为OpenAI消息格式
        
        将工具结果转换为可以发送给LLM的消息格式
        符合OpenAI Function Calling API的tool角色消息规范
        """
        import json
        
        # 如果执行成功,返回result;如果失败,返回error信息
        content = self.result if self.success else {"error": self.error}
        
        return {
            "role": "tool",
            "tool_call_id": self.tool_call_id,
            "name": self.tool_name,
            "content": json.dumps(content, ensure_ascii=False)
        }
    
    def __str__(self) -> str:
        status = "✓" if self.success else "✗"
        return f"ToolResult({status} {self.tool_name}, {self.execution_time:.2f}s)"
