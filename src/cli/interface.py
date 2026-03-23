"""
CLI 交互界面

处理用户输入和对话循环

作者: AI Agent Learning Project
日期: 2026-03-23
"""

from src.cli.formatter import CLIFormatter
from src.llm.client import LLMClient
from src.core.message import Message
from src.core.logger import get_logger

logger = get_logger()


class CLIInterface:
    """CLI 交互界面"""
    
    # 退出命令列表
    EXIT_COMMANDS = ["exit", "quit", "再见", "退出", "bye"]
    
    def __init__(self, llm_client: LLMClient, system_prompt: str):
        """
        初始化 CLI 界面
        
        参数:
            llm_client: LLM 客户端实例
            system_prompt: 系统提示
        """
        self.formatter = CLIFormatter()
        self.llm_client = llm_client
        self.system_prompt = system_prompt
        
        # 消息历史(简化版,暂不包含上下文记忆)
        self.messages = [Message.create_system_message(system_prompt)]
        
        logger.info("CLI 界面初始化成功")
    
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
                    break
                
                # 记录用户消息
                user_message = Message.create_user_message(user_input)
                self.messages.append(user_message)
                
                # 转换为 OpenAI API 格式
                api_messages = [msg.to_openai_format() for msg in self.messages]
                
                # 调用 LLM API
                logger.info(f"用户输入: {user_input[:50]}...")
                reply = self.llm_client.chat(api_messages)
                
                # 记录助手回复
                assistant_message = Message.create_assistant_message(reply)
                self.messages.append(assistant_message)
                
                # 显示回复
                self.formatter.print_assistant_reply(reply)
                
            except KeyboardInterrupt:
                # 用户按 Ctrl+C
                self.formatter.print_info("\n\n👋 再见!")
                logger.info("用户中断对话")
                break
                
            except Exception as e:
                # 处理其他异常
                self.formatter.print_error(f"{e}")
                logger.exception("对话过程中发生错误")
