"""
FastAPI Web应用入口（MVP版本）

提供REST API和WebSocket服务，实现Web多用户架构的核心功能。

功能：
1. REST API: 会话管理（创建、查询、删除）
2. WebSocket: 实时对话通信
3. 健康检查: 服务状态监控

MVP限制：
- 使用内存存储（非Redis），服务器重启数据丢失
- 暂无速率限制和CORS配置
- 暂无心跳机制
"""
# ⚠️ 重要：必须在导入任何模块之前设置编码
import sys
import os
import io

# 设置标准输出编码为UTF-8（修复Windows环境中文编码问题）
if sys.platform == 'win32':
    # 设置环境变量（必须在任何导入之前）
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'
    
    # 重新包装stdout和stderr为UTF-8
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
    if hasattr(sys.stderr, 'buffer'):
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace', line_buffering=True)

# 现在才导入其他模块
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from uuid import UUID
import json
from typing import Optional, Dict

# 添加项目根目录到sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 导入内部模块
from loguru import logger  # 用于异常处理中的日志记录
from src.web.models import WebSession, Message, MessageRole
from src.web.session import MemorySessionStore
from src.agent.executor import AgentExecutor
from src.llm.client import LLMClient
from src.tools import tool_registry
from src.config.settings import settings
from src.memory import RAGMemoryStore

#=============================================================================
# 全局实例初始化
#=============================================================================

app = FastAPI(
    title="AI Agent Web API",
    description="Web多用户智能体对话服务（MVP版本）",
    version="0.1.0"
)

# 配置CORS（允许前端开发服务器访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173", 
        "http://127.0.0.1:5173",
        "http://localhost:5174",  # Vite备用端口
        "http://127.0.0.1:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局存储实例
session_store = MemorySessionStore()

# 🔥 RAG 记忆存储（新增）
try:
    rag_memory = RAGMemoryStore(
        api_key=settings.OPENAI_API_KEY,
        persist_directory="data/vectordb"
    )
    logger.info("✅ RAG 记忆系统已启用")
except Exception as e:
    logger.warning(f"⚠️ RAG 记忆系统初始化失败，将不使用语义检索: {e}")
    rag_memory = None

# Agent执行器（复用现有代码）
llm_client = LLMClient(
    api_key=settings.OPENAI_API_KEY,
    model=settings.OPENAI_MODEL,
    base_url=settings.OPENAI_BASE_URL or "https://api.openai.com/v1",
    temperature=0.7,
    max_tokens=2000
)
agent_executor = AgentExecutor(llm_client, tool_registry)

#=============================================================================
# REST API端点
#=============================================================================

@app.get("/health")
async def health_check():
    """
    健康检查端点
    
    Returns:
        服务状态和当前时间戳
    """
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@app.post("/sessions", response_model=WebSession, status_code=201)
async def create_session(metadata: Optional[Dict] = None):
    """
    创建新会话
    
    Args:
        metadata: 可选的元数据（如用户代理、IP等）
        
    Returns:
        新创建的WebSession对象
    """
    session = await session_store.create_session(metadata=metadata)
    return session


@app.get("/sessions/{session_id}", response_model=WebSession)
async def get_session(session_id: UUID):
    """
    获取会话信息
    
    Args:
        session_id: 会话UUID
        
    Returns:
        WebSession对象
        
    Raises:
        HTTPException: 会话不存在时返回404
    """
    session = await session_store.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@app.delete("/sessions/{session_id}", status_code=204)
async def delete_session(session_id: UUID):
    """
    删除会话
    
    Args:
        session_id: 会话UUID
        
    Raises:
        HTTPException: 会话不存在时返回404
    """
    success = await session_store.delete_session(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return None


@app.get("/sessions/{session_id}/messages")
async def get_messages(session_id: UUID, limit: int = 50):
    """
    获取会话的消息历史
    
    Args:
        session_id: 会话UUID
        limit: 返回的最大消息数（默认50）
        
    Returns:
        包含session_id和messages列表的字典
        
    Raises:
        HTTPException: 会话不存在时返回404
    """
    session = await session_store.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    messages = await session_store.get_messages(session_id, limit=min(limit, 100))
    return {
        "session_id": session_id,
        "messages": messages
    }


#=============================================================================
# WebSocket端点
#=============================================================================

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: UUID):
    """
    WebSocket连接端点
    
    处理实时对话通信。用户通过WebSocket发送消息，智能体实时返回回复。
    
    Args:
        websocket: WebSocket连接对象
        session_id: 会话UUID
        
    消息协议：
        客户端->服务器: {"type": "user_message", "payload": {"content": "..."}}
        服务器->客户端: {"type": "assistant_message", "payload": {"content": "...", "is_final": true}}
        服务器->客户端: {"type": "error", "payload": {"code": "...", "message": "..."}}
    """
    # 验证会话是否存在
    session = await session_store.get_session(session_id)
    if not session:
        await websocket.close(code=1008, reason="Session not found")
        return
    
    # 接受WebSocket连接
    await websocket.accept()
    print(f"[WebSocket] 会话 {session_id} 已连接")
    
    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            if message_data.get("type") == "user_message":
                # 处理用户消息
                await handle_user_message(
                    websocket=websocket,
                    session_id=session_id,
                    content=message_data["payload"]["content"]
                )
            
    except WebSocketDisconnect:
        print(f"[WebSocket] 会话 {session_id} 已断开")
    except Exception as e:
        print(f"[WebSocket] 错误: {e}")
        await websocket.send_json({
            "type": "error",
            "payload": {
                "code": "INTERNAL_ERROR",
                "message": "服务器内部错误",
                "details": str(e)
            }
        })


async def handle_user_message(websocket: WebSocket, session_id: UUID, content: str):
    """
    处理用户消息并调用Agent生成回复
    
    Args:
        websocket: WebSocket连接对象
        session_id: 会话UUID
        content: 用户消息内容
    """
    # 1. 保存用户消息
    user_message = Message(
        session_id=session_id,
        role=MessageRole.USER,
        content=content
    )
    await session_store.add_message(user_message)
    
    # 2. 获取消息历史（转换为Agent需要的格式）
    messages = await session_store.get_messages(session_id, limit=10)
    agent_messages = [
        {"role": msg.role.value, "content": msg.content}
        for msg in reversed(messages)  # Agent需要正序消息
    ]
    
    # 🔥 2.5. RAG 语义检索（如果启用）
    if rag_memory:
        try:
            relevant_history = await rag_memory.search_relevant_history(
                query=content,
                session_id=str(session_id),
                k=3,
                score_threshold=0.75
            )
            
            if relevant_history:
                # 构建 RAG 上下文
                rag_context = "\n".join([
                    f"- {result['content'][:200]}..."
                    for result in relevant_history
                ])
                
                # 插入 system 消息（在最前面）
                agent_messages.insert(0, {
                    "role": "system",
                    "content": f"""相关历史记忆：
{rag_context}

请参考以上历史对话回答用户问题。"""
                })
                
                logger.info(f"🔍 RAG 检索到 {len(relevant_history)} 条相关记录")
        except Exception as e:
            logger.warning(f"⚠️ RAG 检索失败: {e}")
    
    # 3. 调用Agent执行引擎（禁用verbose避免中文日志编码问题）
    try:
        response_content = agent_executor.run(content, agent_messages, verbose=False)
        
        # 4. 保存Assistant回复
        assistant_message = Message(
            session_id=session_id,
            role=MessageRole.ASSISTANT,
            content=response_content
        )
        await session_store.add_message(assistant_message)
        
        # 🔥 4.5. 保存到 RAG 向量库
        if rag_memory:
            try:
                await rag_memory.add_conversation_turn(
                    session_id=str(session_id),
                    user_message=content,
                    assistant_message=response_content,
                    timestamp=datetime.utcnow().isoformat()
                )
            except Exception as e:
                logger.warning(f"⚠️ 保存到 RAG 失败: {e}")
        
        # 5. 发送回复给客户端
        await websocket.send_json({
            "type": "assistant_message",
            "payload": {
                "content": response_content,
                "is_final": True,
                "message_id": str(assistant_message.message_id)
            }
        })
        
    except Exception as e:
        # 安全地处理异常信息（确保可以JSON序列化）
        import traceback
        
        # 使用logger而不是print，logger已经配置了UTF-8
        logger.error(f"Agent执行失败: {type(e).__name__}")
        logger.debug(traceback.format_exc())
        
        # 发送错误消息
        try:
            # 构造安全的错误消息（避免中文编码问题）
            error_message = f"{type(e).__name__}: {str(e)[:200]}"  # 限制长度
            
            await websocket.send_json({
                "type": "error",
                "payload": {
                    "code": "LLM_API_ERROR",
                    "message": "AI service error occurred",
                    "details": error_message
                }
            })
        except Exception as send_error:
            logger.error(f"Failed to send error message: {send_error}")


#=============================================================================
# 启动入口
#=============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True  # 开发模式下自动重载
    )
