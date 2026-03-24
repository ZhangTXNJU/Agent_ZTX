"""
基于文件的对话存储实现

使用JSON文件存储对话历史
作者: AI Agent Learning Project  
日期: 2026-03-24
"""

import json
from pathlib import Path
from typing import List, Optional
from src.storage.models import Conversation
from src.core.logger import get_logger

logger = get_logger()


class FileStorage:
    """
    基于JSON文件的对话存储
    
    目录结构示例:
        data/conversations/
            ├── 20260324_103045.json
            ├── 20260324_114523.json
            └── ...
    
    每个文件包含一个完整的对话会话
    """
    
    def __init__(self, storage_dir: str = "data/conversations"):
        """
        初始化文件存储
        
        参数:
            storage_dir: 对话历史存储目录路径
        
        说明:
            - 如果目录不存在会自动创建
            - 使用相对路径时,相对于项目根目录
        """
        self.storage_dir = Path(storage_dir)
        # 创建目录(parents=True 表示创建父目录, exist_ok=True 表示已存在不报错)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"✅ 对话存储初始化: {self.storage_dir.absolute()}")
    
    def save_conversation(self, conversation: Conversation) -> None:
        """
        保存对话到JSON文件
        
        参数:
            conversation: 要保存的对话对象
        
        实现细节:
            1. 文件名 = session_id.json
            2. 先写入临时文件(.tmp)
            3. 写入成功后原子性重命名为正式文件
            4. 这样可以避免写入过程中程序崩溃导致文件损坏
        
        抛出:
            Exception: 写入失败时抛出异常
        """
        # 生成文件路径
        file_path = self.storage_dir / f"{conversation.session_id}.json"
        temp_path = file_path.with_suffix('.tmp')
        
        try:
            # 将 Pydantic 模型转换为字典
            data = conversation.model_dump(mode='json')
            
            # 先写入临时文件
            with temp_path.open('w', encoding='utf-8') as f:
                json.dump(
                    data,
                    f,
                    ensure_ascii=False,  # 支持中文等Unicode字符
                    indent=2,            # 美化输出,方便人类阅读
                    default=str          # 处理datetime等特殊类型
                )
            
            # 原子性重命名(覆盖旧文件)
            temp_path.replace(file_path)
            
            logger.debug(f"💾 对话已保存: {file_path.name}")
            
        except Exception as e:
            logger.error(f"❌ 保存对话失败: {e}")
            # 清理临时文件
            if temp_path.exists():
                temp_path.unlink()
            raise
    
    def load_conversation(self, session_id: str) -> Optional[Conversation]:
        """
        从文件加载对话
        
        参数:
            session_id: 会话ID
        
        返回:
            Conversation对象,如果文件不存在或损坏则返回None
        """
        file_path = self.storage_dir / f"{session_id}.json"
        
        # 检查文件是否存在
        if not file_path.exists():
            logger.warning(f"⚠️ 会话文件不存在: {session_id}")
            return None
        
        try:
            # 读取JSON文件
            with file_path.open('r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 反序列化为Pydantic对象
            conversation = Conversation(**data)
            
            logger.info(
                f"📂 加载会话: {session_id} "
                f"({conversation.get_message_count()} 条消息)"
            )
            return conversation
            
        except Exception as e:
            logger.error(f"❌ 加载会话失败 {session_id}: {e}")
            return None
    
    def list_conversations(self, limit: int = 50) -> List[dict]:
        """
        列出所有会话的摘要信息
        
        参数:
            limit: 最多返回的会话数量
        
        返回:
            会话摘要列表,按更新时间倒序:
            [
                {
                    "session_id": "20260324_103045",
                    "created_at": "2026-03-24T10:30:45",
                    "updated_at": "2026-03-24T11:25:30", 
                    "message_count": 12
                },
                ...
            ]
        """
        conversations = []
        
        # 遍历所有JSON文件
        for file_path in self.storage_dir.glob("*.json"):
            # 跳过临时文件
            if file_path.suffix == '.tmp':
                continue
            
            try:
                with file_path.open('r', encoding='utf-8') as f:
                    data = json.load(f)
                
                conversations.append({
                    "session_id": data["session_id"],
                    "created_at": data["created_at"],
                    "updated_at": data["updated_at"],
                    "message_count": len(data["messages"])
                })
                
            except Exception as e:
                # 文件损坏,记录警告但继续处理其他文件
                logger.warning(f"⚠️ 跳过损坏的文件 {file_path.name}: {e}")
        
        # 按更新时间倒序排列(最新的在前)
        conversations.sort(key=lambda x: x["updated_at"], reverse=True)
        
        # 限制返回数量
        return conversations[:limit]
    
    def get_latest_session_id(self) -> Optional[str]:
        """
        获取最新的会话ID
        
        返回:
            最新会话的session_id,如果没有历史则返回None
        """
        conversations = self.list_conversations(limit=1)
        if conversations:
            return conversations[0]["session_id"]
        return None
    
    def delete_conversation(self, session_id: str) -> bool:
        """
        删除指定会话
        
        参数:
            session_id: 要删除的会话ID
        
        返回:
            True表示删除成功, False表示文件不存在
        """
        file_path = self.storage_dir / f"{session_id}.json"
        
        if not file_path.exists():
            logger.warning(f"⚠️ 要删除的会话不存在: {session_id}")
            return False
        
        try:
            file_path.unlink()
            logger.info(f"🗑️ 删除会话: {session_id}")
            return True
        except Exception as e:
            logger.error(f"❌ 删除会话失败: {e}")
            return False
