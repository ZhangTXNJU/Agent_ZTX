"""
记忆管理模块

本模块实现 AI Agent 的记忆系统，包括：
- RAG (检索增强生成) 向量存储
- 对话摘要和压缩
- 智能上下文构建

模块结构：
- rag_memory.py: 基于向量数据库的长期记忆
- summarizer.py: 对话摘要器（中期记忆）
- context_builder.py: 智能上下文构建器
- hybrid_manager.py: 混合记忆管理器（整合所有组件）
"""

from .rag_memory import RAGMemoryStore

__all__ = [
    "RAGMemoryStore",
]
