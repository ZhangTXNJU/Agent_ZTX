"""
RAG 向量记忆存储

基于向量数据库（Chroma）的长期记忆系统，支持：
- 对话历史的向量化存储
- 语义相似度检索
- 会话隔离和管理
"""

import uuid
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter

from loguru import logger


class RAGMemoryStore:
    """
    基于向量数据库的 RAG 记忆系统
    
    功能：
    1. 将对话历史向量化存储
    2. 根据用户问题语义检索相关历史
    3. 支持会话级别的隔离和管理
    
    使用示例：
        rag = RAGMemoryStore(api_key="sk-xxx")
        
        # 添加对话
        await rag.add_conversation_turn(
            session_id="uuid",
            user_message="北京天气怎么样？",
            assistant_message="今天晴，20度"
        )
        
        # 检索相关历史
        results = await rag.search_relevant_history(
            query="天气查询",
            session_id="uuid",
            k=3
        )
    """
    
    def __init__(
        self,
        api_key: str,
        persist_directory: str = "data/vectordb",
        collection_name: str = "conversation_memory",
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ):
        """
        初始化 RAG 记忆存储
        
        Args:
            api_key: OpenAI API Key（用于生成 Embeddings）
            persist_directory: 向量数据库持久化目录
            collection_name: 集合名称
            chunk_size: 文本分块大小
            chunk_overlap: 分块重叠大小
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        # 初始化 Embeddings 模型
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=api_key,
            model="text-embedding-ada-002"  # 最便宜的嵌入模型
        )
        
        # 初始化向量数据库
        self.vectorstore = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory=str(self.persist_directory)
        )
        
        # 初始化文本分割器（用于长文本）
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""]
        )
        
        logger.info(f"✅ RAG 记忆存储初始化成功: {persist_directory}")
    
    async def add_conversation_turn(
        self,
        session_id: str,
        user_message: str,
        assistant_message: str,
        timestamp: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        添加一轮对话到向量数据库
        
        Args:
            session_id: 会话 ID
            user_message: 用户消息
            assistant_message: 助手回复
            timestamp: 时间戳（可选）
            metadata: 额外元数据（可选）
        
        Returns:
            记录的唯一 ID
        """
        # 生成时间戳
        if timestamp is None:
            timestamp = datetime.utcnow().isoformat()
        
        # 构建对话文本
        conversation_text = self._format_conversation(
            user_message, 
            assistant_message
        )
        
        # 构建元数据
        doc_metadata = {
            "session_id": session_id,
            "timestamp": timestamp,
            "type": "conversation",
            "user_query": user_message[:200],  # 截断以节省空间
            **(metadata or {})
        }
        
        # 生成唯一 ID
        doc_id = str(uuid.uuid4())
        
        try:
            # 添加到向量数据库
            self.vectorstore.add_texts(
                texts=[conversation_text],
                metadatas=[doc_metadata],
                ids=[doc_id]
            )
            
            # 持久化
            self.vectorstore.persist()
            
            logger.debug(
                f"💾 对话已保存到向量库: session={session_id[:8]}, id={doc_id[:8]}"
            )
            
            return doc_id
            
        except Exception as e:
            logger.error(f"❌ 保存对话失败: {e}")
            raise
    
    async def search_relevant_history(
        self,
        query: str,
        session_id: Optional[str] = None,
        k: int = 5,
        score_threshold: float = 0.7,
        filter_metadata: Optional[Dict] = None
    ) -> List[Dict]:
        """
        语义检索相关历史对话
        
        Args:
            query: 查询文本（用户当前问题）
            session_id: 限制在某个会话内（可选）
            k: 返回最相关的 k 条结果
            score_threshold: 相似度阈值（0-1，越高越相似）
            filter_metadata: 额外的过滤条件
        
        Returns:
            相关对话列表，格式：
            [
                {
                    "content": "对话内容",
                    "metadata": {"session_id": "...", ...},
                    "score": 0.85
                },
                ...
            ]
        """
        try:
            # 构建过滤条件
            filter_dict = filter_metadata or {}
            if session_id:
                filter_dict["session_id"] = session_id
            
            # 执行相似度检索
            results = self.vectorstore.similarity_search_with_score(
                query=query,
                k=k,
                filter=filter_dict if filter_dict else None
            )
            
            # 过滤低相似度结果并格式化
            filtered_results = []
            for doc, score in results:
                # Chroma 返回的是距离，需要转换为相似度
                # 距离越小越相似，这里简单处理：similarity = 1 / (1 + distance)
                similarity = 1 / (1 + score)
                
                if similarity >= score_threshold:
                    filtered_results.append({
                        "content": doc.page_content,
                        "metadata": doc.metadata,
                        "score": similarity
                    })
            
            logger.debug(
                f"🔍 RAG 检索完成: query='{query[:30]}...', "
                f"找到 {len(filtered_results)}/{k} 条相关记录"
            )
            
            return filtered_results
            
        except Exception as e:
            logger.error(f"❌ RAG 检索失败: {e}")
            return []
    
    async def get_session_history(
        self,
        session_id: str,
        limit: int = 50
    ) -> List[Dict]:
        """
        获取会话的所有历史记录
        
        Args:
            session_id: 会话 ID
            limit: 最多返回的记录数
        
        Returns:
            历史记录列表
        """
        try:
            # 使用空查询 + session_id 过滤
            results = self.vectorstore.similarity_search(
                query="",  # 空查询返回所有匹配过滤条件的文档
                k=limit,
                filter={"session_id": session_id}
            )
            
            return [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata
                }
                for doc in results
            ]
            
        except Exception as e:
            logger.error(f"❌ 获取会话历史失败: {e}")
            return []
    
    async def delete_session(self, session_id: str) -> bool:
        """
        删除会话的所有向量记录
        
        Args:
            session_id: 会话 ID
        
        Returns:
            是否删除成功
        """
        try:
            # Chroma 不直接支持按 metadata 删除
            # 需要先查询出所有文档 ID，然后删除
            results = self.vectorstore.get(
                where={"session_id": session_id}
            )
            
            if results and results['ids']:
                self.vectorstore.delete(ids=results['ids'])
                self.vectorstore.persist()
                
                logger.info(f"🗑️ 已删除会话 {session_id} 的 {len(results['ids'])} 条记录")
                return True
            else:
                logger.warning(f"⚠️ 会话 {session_id} 无记录")
                return False
                
        except Exception as e:
            logger.error(f"❌ 删除会话失败: {e}")
            return False
    
    async def get_stats(self) -> Dict:
        """
        获取向量库统计信息
        
        Returns:
            统计信息字典
        """
        try:
            collection = self.vectorstore._collection
            count = collection.count()
            
            return {
                "total_records": count,
                "collection_name": collection.name,
                "persist_directory": str(self.persist_directory)
            }
        except Exception as e:
            logger.error(f"❌ 获取统计信息失败: {e}")
            return {}
    
    def _format_conversation(
        self, 
        user_message: str, 
        assistant_message: str
    ) -> str:
        """
        格式化对话文本
        
        将一轮对话格式化为适合向量化的文本
        
        Args:
            user_message: 用户消息
            assistant_message: 助手回复
        
        Returns:
            格式化的对话文本
        """
        return f"""用户: {user_message}

助手: {assistant_message}"""


# 使用示例
if __name__ == "__main__":
    """
    RAG 记忆存储测试
    
    运行方式: python -m src.memory.rag_memory
    """
    import asyncio
    from dotenv import load_dotenv
    import os
    
    load_dotenv()
    
    async def test_rag():
        # 初始化
        rag = RAGMemoryStore(
            api_key=os.getenv("OPENAI_API_KEY"),
            persist_directory="data/test_vectordb"
        )
        
        # 添加测试对话
        session_id = "test-session-001"
        
        await rag.add_conversation_turn(
            session_id=session_id,
            user_message="北京天气怎么样？",
            assistant_message="北京今天晴，温度 20-25°C，适合外出。"
        )
        
        await rag.add_conversation_turn(
            session_id=session_id,
            user_message="我喜欢打篮球",
            assistant_message="好的，记住了！打篮球是很好的运动。"
        )
        
        # 检索测试
        results = await rag.search_relevant_history(
            query="适合运动吗？",
            session_id=session_id,
            k=3
        )
        
        print("\n🔍 检索结果：")
        for i, result in enumerate(results, 1):
            print(f"\n{i}. 相似度: {result['score']:.2f}")
            print(f"   内容: {result['content'][:100]}...")
        
        # 统计信息
        stats = await rag.get_stats()
        print(f"\n📊 统计信息: {stats}")
    
    asyncio.run(test_rag())
