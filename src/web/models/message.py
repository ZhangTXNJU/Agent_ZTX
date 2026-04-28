"""
消息实体模型

定义对话消息的数据结构和验证规则
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict
from enum import Enum
from uuid import UUID, uuid4


class MessageRole(str, Enum):
    """
    消息角色枚举
    
    定义消息发送者的类型：
    - USER: 用户发送的消息
    - ASSISTANT: 智能体回复
    - TOOL: 工具执行结果
    """
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class Message(BaseModel):
    """
    消息实体模型
    
    表示对话中的单条消息（用户、智能体或工具）。
    
    Attributes:
        message_id: UUID格式的唯一标识符
        session_id: 所属会话的ID（外键）
        role: 消息角色（user/assistant/tool）
        content: 消息文本内容（1-10000字符）
        timestamp: 消息发送时间（UTC）
        tool_calls: 工具调用信息（仅assistant角色）
        tool_call_id: 关联的tool_call ID（仅tool角色）
    """
    message_id: UUID = Field(default_factory=uuid4, description="消息唯一标识符")
    session_id: UUID = Field(..., description="所属会话ID")
    role: MessageRole = Field(..., description="消息角色")
    content: str = Field(..., min_length=1, max_length=10000, description="消息内容")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="消息时间戳（UTC）")
    tool_calls: Optional[List[Dict]] = Field(default=None, description="工具调用信息（仅assistant）")
    tool_call_id: Optional[str] = Field(default=None, description="关联的tool_call ID（仅tool）")

    class Config:
        json_schema_extra = {
            "example": {
                "message_id": "msg-123456",
                "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "role": "user",
                "content": "北京的天气怎么样？",
                "timestamp": "2026-03-26T10:00:00Z"
            }
        }
