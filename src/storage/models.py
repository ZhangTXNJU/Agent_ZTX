"""
对话数据模型

定义对话和消息的数据结构
作者: AI Agent Learning Project
日期: 2026-03-24
"""

from datetime import datetime
from typing import List
from pydantic import BaseModel, Field


class Message(BaseModel):
    """
    对话中的单条消息
    
    属性:
        role: 消息角色(user/assistant/system)
        content: 消息内容
        timestamp: 消息时间戳
    """
    role: str  # "user" | "assistant" | "system"
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        """转换为字典格式(用于OpenAI API)"""
        return {
            "role": self.role,
            "content": self.content
        }


class Conversation(BaseModel):
    """
    对话会话
    
    属性:
        session_id: 会话唯一标识符
        created_at: 创建时间
        updated_at: 最后更新时间
        messages: 消息列表
    """
    session_id: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    messages: List[Message] = []
    
    def add_message(self, role: str, content: str) -> None:
        """
        添加消息到对话
        
        参数:
            role: 消息角色
            content: 消息内容
        """
        message = Message(role=role, content=content)
        self.messages.append(message)
        self.updated_at = datetime.now()
    
    def get_openai_messages(self) -> List[dict]:
        """
        获取OpenAI API格式的消息列表
        
        返回:
            [{"role": "user", "content": "..."}, ...]
        """
        return [msg.to_dict() for msg in self.messages]
    
    def get_message_count(self) -> int:
        """获取消息数量"""
        return len(self.messages)
