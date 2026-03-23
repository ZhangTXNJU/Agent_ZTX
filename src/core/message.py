"""
消息数据模型

定义对话中的消息结构,使用 Pydantic 提供类型安全和验证

作者: AI Agent Learning Project
日期: 2026-03-23
"""

from datetime import datetime
from typing import Literal, Optional, Dict
from pydantic import BaseModel, Field


class Message(BaseModel):
    """
    消息数据模型
    
    代表对话中的单条消息,包含三种角色:
    - system: 系统消息(定义 Agent 行为)
    - user: 用户消息
    - assistant: AI 助手回复
    
    属性:
        role: 消息角色
        content: 消息内容
        timestamp: 消息时间戳(system 消息可为 None)
        token_count: Token 数量(可选,用于成本计算)
    
    使用示例:
        # 创建用户消息
        user_msg = Message(
            role="user",
            content="你好",
            timestamp=datetime.now()
        )
        
        # 创建系统消息
        system_msg = Message(
            role="system",
            content="你是一个智能助手"
        )
    """
    
    role: Literal["system", "user", "assistant"] = Field(
        ...,
        description="消息角色: system(系统), user(用户), assistant(助手)"
    )
    
    content: str = Field(
        ...,
        min_length=1,
        description="消息内容,不能为空"
    )
    
    timestamp: Optional[datetime] = Field(
        default=None,
        description="消息时间戳,system 消息通常为 None"
    )
    
    token_count: Optional[int] = Field(
        default=None,
        ge=0,
        description="消息的 Token 数量(可选,用于成本计算)"
    )
    
    # Pydantic 配置
    model_config = {
        # JSON 序列化配置
        "json_encoders": {
            datetime: lambda v: v.isoformat() if v else None
        }
    }
    
    def to_openai_format(self) -> Dict[str, str]:
        """
        转换为 OpenAI API 所需的格式
        
        返回:
            包含 role 和 content 的字典
        
        注意:
            OpenAI API 只需要 role 和 content,不需要 timestamp 等额外字段
        
        使用示例:
            msg = Message(role="user", content="Hello")
            api_format = msg.to_openai_format()
            # 输出: {"role": "user", "content": "Hello"}
        """
        return {
            "role": self.role,
            "content": self.content
        }
    
    @classmethod
    def create_system_message(cls, content: str) -> "Message":
        """
        便捷方法:创建系统消息
        
        参数:
            content: 系统提示内容
        
        返回:
            Message 实例
        
        使用示例:
            system_msg = Message.create_system_message(
                "你是一个智能助手"
            )
        """
        return cls(
            role="system",
            content=content,
            timestamp=None  # 系统消息无时间戳
        )
    
    @classmethod
    def create_user_message(cls, content: str) -> "Message":
        """
        便捷方法:创建用户消息
        
        参数:
            content: 用户输入内容
        
        返回:
            Message 实例
        """
        return cls(
            role="user",
            content=content,
            timestamp=datetime.now()
        )
    
    @classmethod
    def create_assistant_message(cls, content: str) -> "Message":
        """
        便捷方法:创建助手消息
        
        参数:
            content: AI 助手回复内容
        
        返回:
            Message 实例
        """
        return cls(
            role="assistant",
            content=content,
            timestamp=datetime.now()
        )
    
    def __str__(self) -> str:
        """
        字符串表示
        
        返回:
            易读的消息描述
        """
        role_emoji = {
            "system": "⚙️",
            "user": "👤",
            "assistant": "🤖"
        }
        
        emoji = role_emoji.get(self.role, "")
        time_str = f" [{self.timestamp.strftime('%H:%M:%S')}]" if self.timestamp else ""
        
        return f"{emoji} {self.role.capitalize()}{time_str}: {self.content[:50]}..."


# 使用示例
if __name__ == "__main__":
    """
    消息模型测试
    
    运行方式: python src/core/message.py
    """
    # 创建各种类型的消息
    system_msg = Message.create_system_message("你是一个智能助手")
    user_msg = Message.create_user_message("你好")
    assistant_msg = Message.create_assistant_message("你好!很高兴见到你")
    
    print("系统消息:", system_msg)
    print("用户消息:", user_msg)
    print("助手消息:", assistant_msg)
    
    print("\nOpenAI API 格式:")
    print(user_msg.to_openai_format())
    
    print("\nJSON 序列化:")
    print(user_msg.model_dump_json(indent=2))
