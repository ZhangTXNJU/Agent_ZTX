"""
内存会话存储（MVP版本）

使用Python字典在内存中存储会话和消息，用于快速原型验证。
生产环境应替换为Redis实现。
"""
from typing import Dict, List, Optional
from uuid import UUID
from datetime import datetime
from ..models import WebSession, Message


class MemorySessionStore:
    """
    基于内存的会话存储
    
    在内存中维护会话和消息数据。适用于单实例开发环境。
    
    注意：
    - 服务器重启后数据会丢失
    - 不支持多实例部署（无法共享状态）
    - 生产环境需替换为RedisSessionStore
    """
    
    def __init__(self):
        """初始化内存存储"""
        self._sessions: Dict[UUID, WebSession] = {}  # session_id -> WebSession
        self._messages: Dict[UUID, List[Message]] = {}  # session_id -> List[Message]
    
    async def create_session(self, metadata: Optional[Dict] = None) -> WebSession:
        """
        创建新会话
        
        Args:
            metadata: 可选的元数据（如用户代理、IP等）
            
        Returns:
            新创建的WebSession对象
        """
        session = WebSession(metadata=metadata)
        self._sessions[session.session_id] = session
        self._messages[session.session_id] = []
        return session
    
    async def get_session(self, session_id: UUID) -> Optional[WebSession]:
        """
        获取会话信息
        
        Args:
            session_id: 会话UUID
            
        Returns:
            WebSession对象，如果不存在则返回None
        """
        return self._sessions.get(session_id)
    
    async def update_session_activity(self, session_id: UUID) -> bool:
        """
        更新会话的最后活跃时间
        
        Args:
            session_id: 会话UUID
            
        Returns:
            更新成功返回True，会话不存在返回False
        """
        session = self._sessions.get(session_id)
        if session:
            session.last_active_at = datetime.utcnow()
            return True
        return False
    
    async def delete_session(self, session_id: UUID) -> bool:
        """
        删除会话及其所有消息
        
        Args:
            session_id: 会话UUID
            
        Returns:
            删除成功返回True，会话不存在返回False
        """
        if session_id in self._sessions:
            del self._sessions[session_id]
            if session_id in self._messages:
                del self._messages[session_id]
            return True
        return False
    
    async def add_message(self, message: Message) -> None:
        """
        添加消息到会话
        
        Args:
            message: Message对象
            
        注意：
        - 自动更新会话的message_count
        - 保持最近100条消息（超出部分会被删除）
        """
        session_id = message.session_id
        
        # 确保会话存在
        if session_id not in self._messages:
            self._messages[session_id] = []
        
        # 添加消息
        self._messages[session_id].append(message)
        
        # 保持最近100条
        if len(self._messages[session_id]) > 100:
            self._messages[session_id] = self._messages[session_id][-100:]
        
        # 更新会话的message_count
        session = self._sessions.get(session_id)
        if session:
            session.message_count = len(self._messages[session_id])
            session.last_active_at = datetime.utcnow()
    
    async def get_messages(self, session_id: UUID, limit: int = 50) -> List[Message]:
        """
        获取会话的消息历史
        
        Args:
            session_id: 会话UUID
            limit: 返回的最大消息数（默认50，最多100）
            
        Returns:
            Message列表（按时间倒序，最新消息在前）
        """
        messages = self._messages.get(session_id, [])
        # 返回最近的limit条消息（倒序）
        return list(reversed(messages[-limit:]))
    
    async def clear_messages(self, session_id: UUID) -> bool:
        """
        清空会话的消息历史
        
        Args:
            session_id: 会话UUID
            
        Returns:
            清空成功返回True，会话不存在返回False
        """
        if session_id in self._messages:
            self._messages[session_id] = []
            session = self._sessions.get(session_id)
            if session:
                session.message_count = 0
            return True
        return False
