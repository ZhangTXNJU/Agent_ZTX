"""
CLI 交互界面

处理用户输入和对话循环

作者: AI Agent Learning Project
日期: 2026-03-23
修改: 2026-03-24 - 添加对话历史持久化功能
"""

from datetime import datetime
from typing import Optional
from src.cli.formatter import CLIFormatter
from src.llm.client import LLMClient
from src.core.message import Message
from src.core.logger import get_logger
from src.storage import FileStorage, Conversation
from src.agent import AgentExecutor
from src.tools import tool_registry

logger = get_logger()


class CLIInterface:
    """CLI 交互界面(支持对话历史持久化)"""
    
    # 退出命令列表
    EXIT_COMMANDS = ["exit", "quit", "再见", "退出", "bye"]
    
    def __init__(
        self,
        llm_client: LLMClient,
        system_prompt: str,
        storage: FileStorage = None,
        auto_save: bool = True,
        resume_session: str = None,
        use_agent: bool = True
    ):
        """
        初始化 CLI 界面
        
        参数:
            llm_client: LLM 客户端实例
            system_prompt: 系统提示
            storage: 文件存储实例(如果为None则创建默认实例)
            auto_save: 是否自动保存对话历史
            resume_session: 要恢复的会话ID(如果为None则创建新会话)
            use_agent: 是否使用Agent模式(支持工具调用)
        """
        self.formatter = CLIFormatter()
        self.llm_client = llm_client
        self.system_prompt = system_prompt
        self.use_agent = use_agent
        
        # 初始化存储层
        self.storage = storage or FileStorage()
        self.auto_save = auto_save
        
        # 初始化Agent执行引擎(如果启用)
        if self.use_agent:
            self.agent_executor = AgentExecutor(
                llm_client=llm_client,
                tool_registry=tool_registry,
                max_iterations=10,
                system_prompt=system_prompt
            )
            logger.info(
                f"Agent模式已启用,可用工具: "
                f"{', '.join(tool_registry.list_tools())}"
            )
        else:
            self.agent_executor = None
        
        # 恢复会话或创建新会话
        if resume_session:
            # 加载历史会话
            self.conversation = self.storage.load_conversation(resume_session)
            
            if self.conversation:
                # 恢复消息历史到self.messages(用于API调用)
                self.messages = []
                for msg in self.conversation.messages:
                    if msg.role == "system":
                        self.messages.append(Message.create_system_message(msg.content))
                    elif msg.role == "user":
                        self.messages.append(Message.create_user_message(msg.content))
                    elif msg.role == "assistant":
                        self.messages.append(Message.create_assistant_message(msg.content))
                
                logger.info(
                    f"✅ 恢复会话: {resume_session} "
                    f"({self.conversation.get_message_count()} 条历史消息)"
                )
            else:
                # 加载失败,创建新会话
                logger.warning(f"加载会话 {resume_session} 失败,创建新会话")
                self._create_new_session(system_prompt)
        else:
            # 创建新会话
            self._create_new_session(system_prompt)
    
    def _create_new_session(self, system_prompt: str):
        """创建新会话"""
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.conversation = Conversation(session_id=session_id)
        self.conversation.add_message("system", system_prompt)
        self.messages = [Message.create_system_message(system_prompt)]
        logger.info(f"CLI 界面初始化成功 (新会话ID: {session_id})")
    
    def run(self):
        """
        运行对话循环
        
        主循环:
        1. 显示欢迎消息
        2. 获取用户输入
        3. 调用 LLM API
        4. 显示回复
        5. 重复步骤 2-4 直到用户退出
        """
        # 显示欢迎消息
        self.formatter.print_welcome()
        
        # 主对话循环
        while True:
            try:
                # 获取用户输入
                user_input = input("\n💬 You: ").strip()
                
                # 检查是否为空输入
                if not user_input:
                    self.formatter.print_info("请输入内容")
                    continue
                
                # 检查是否为退出命令
                if user_input.lower() in self.EXIT_COMMANDS:
                    self.formatter.print_info("\n👋 再见!")
                    logger.info("用户退出对话")
                    # 退出前保存对话
                    self._save_on_exit()
                    break
                
                # 记录用户消息
                user_message = Message.create_user_message(user_input)
                self.messages.append(user_message)
                
                # 同时保存到Conversation对象
                self.conversation.add_message("user", user_input)
                
                # 调用 LLM (根据模式选择)
                logger.info(f"用户输入: {user_input[:50]}...")
                
                if self.use_agent and self.agent_executor:
                    # Agent模式: 支持工具调用
                    # 显示处理提示
                    self.formatter.print_info("🤖 AI正在思考...")
                    
                    # 转换消息格式(去除Message包装,直接使用字典)
                    api_messages = [msg.to_openai_format() for msg in self.messages]
                    
                    # 使用AgentExecutor执行(会修改messages列表)
                    reply = self.agent_executor.run(
                        user_input="",  # 用户输入已经在messages中
                        messages=api_messages,
                        verbose=False
                    )
                else:
                    # 普通模式: 直接对话
                    api_messages = [msg.to_openai_format() for msg in self.messages]
                    reply = self.llm_client.chat(api_messages)
                
                # 记录助手回复
                assistant_message = Message.create_assistant_message(reply)
                self.messages.append(assistant_message)
                
                # 同时保存到Conversation对象
                self.conversation.add_message("assistant", reply)
                
                # 自动保存对话历史
                if self.auto_save:
                    try:
                        self.storage.save_conversation(self.conversation)
                    except Exception as e:
                        logger.error(f"保存对话失败: {e}")
                
                # 显示回复
                self.formatter.print_assistant_reply(reply)
                
            except KeyboardInterrupt:
                # 用户按 Ctrl+C
                self.formatter.print_info("\n\n👋 再见!")
                logger.info("用户中断对话")
                # 退出前保存对话
                self._save_on_exit()
                break
                
            except Exception as e:
                # 处理其他异常
                self.formatter.print_error(f"{e}")
                logger.exception("对话过程中发生错误")
    
    def _save_on_exit(self):
        """退出时保存对话"""
        if self.auto_save and self.conversation.get_message_count() > 1:
            try:
                self.storage.save_conversation(self.conversation)
                logger.info(f"💾 对话已保存 ({self.conversation.get_message_count()} 条消息)")
            except Exception as e:
                logger.error(f"❌ 保存对话失败: {e}")
