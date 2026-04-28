"""
会话实体模型

定义Web会话的数据结构和验证规则
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict
from uuid import UUID, uuid4


class WebSession(BaseModel):
    """
    Web会话实体模型
    
    代表单个用户与智能体的交互会话。每个会话包含元数据和消息历史。
    
    Attributes:
        session_id: UUID格式的唯一标识符
        created_at: 会话创建时间（UTC）
        last_active_at: 最后活跃时间，用于判断会话是否超时
        message_count: 当前会话的消息总数（0-100）
        metadata: 可选的扩展元数据（如用户代理、IP等）
    """
    session_id: UUID = Field(default_factory=uuid4, description="会话唯一标识符")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="会话创建时间（UTC）")
    last_active_at: datetime = Field(default_factory=datetime.utcnow, description="最后活跃时间（UTC）")
    message_count: int = Field(default=0, ge=0, le=100, description="消息总数（0-100）")
    metadata: Optional[Dict] = Field(default=None, description="扩展元数据")

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "created_at": "2026-03-26T10:00:00Z",
                "last_active_at": "2026-03-26T10:30:00Z",
                "message_count": 5,
                "metadata": {"user_agent": "Mozilla/5.0"}
            }
        }
