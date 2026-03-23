"""
消息模型测试
测试 Message 数据模型的验证和序列化功能
"""

import pytest
from datetime import datetime
from pydantic import ValidationError


class TestMessage:
    """Message 模型测试套件"""
    
    def test_create_user_message(self):
        """测试创建用户消息"""
        from src.core.message import Message
        
        msg = Message(
            role="user",
            content="你好",
            timestamp=datetime.now()
        )
        
        assert msg.role == "user"
        assert msg.content == "你好"
        assert msg.timestamp is not None
    
    def test_create_assistant_message(self):
        """测试创建助手消息"""
        from src.core.message import Message
        
        msg = Message(
            role="assistant",
            content="你好!我是 AI 助手"
        )
        
        assert msg.role == "assistant"
        assert msg.content == "你好!我是 AI 助手"
    
    def test_create_system_message(self):
        """测试创建系统消息"""
        from src.core.message import Message
        
        msg = Message(
            role="system",
            content="你是一个智能助手"
        )
        
        assert msg.role == "system"
        assert msg.timestamp is None  # system 消息无时间戳
    
    def test_invalid_role(self):
        """测试无效的角色"""
        from src.core.message import Message
        
        with pytest.raises(ValidationError):
            Message(role="invalid_role", content="test")
    
    def test_empty_content(self):
        """测试空内容"""
        from src.core.message import Message
        
        with pytest.raises(ValidationError):
            Message(role="user", content="")
    
    def test_to_openai_format(self):
        """测试转换为 OpenAI API 格式"""
        from src.core.message import Message
        
        msg = Message(role="user", content="Hello")
        openai_msg = msg.to_openai_format()
        
        assert openai_msg == {"role": "user", "content": "Hello"}
        assert "timestamp" not in openai_msg  # 时间戳不应包含在 API 格式中
