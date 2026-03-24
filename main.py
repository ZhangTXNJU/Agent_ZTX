"""
AI Agent 主程序入口

这是 Agent 应用的启动文件,负责:
1. 加载配置
2. 初始化日志系统
3. 启动 CLI 交互界面
4. 优雅处理异常和退出

作者: AI Agent Learning Project
日期: 2026-03-23
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径,确保可以导入 src 模块
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def main():
    """
    主函数 - 应用程序入口点
    
    工作流程:
    1. 加载配置(从 .env 文件)
    2. 初始化日志系统
    3. 创建 LLM 客户端
    4. 询问用户是否恢复上次会话
    5. 启动 CLI 交互界面
    6. 优雅退出并清理资源
    """
    try:
        # 导入模块
        from src.core.config import AgentConfig
        from src.core.logger import setup_logger
        from src.llm.client import LLMClient
        from src.cli.interface import CLIInterface
        from src.storage import FileStorage
        
        # 导入工具(会自动注册到tool_registry)
        import src.tools.weather  # noqa: F401
        
        print("🤖 AI Agent 启动中...")
        
        # 1. 加载配置
        config = AgentConfig()
        print(f"✅ 配置加载成功: model={config.openai_model}")
        
        # 2. 初始化日志系统
        logger = setup_logger(config.log_level, config.log_dir)
        logger.info("="* 50)
        logger.info("AI Agent 启动")
        logger.info("="* 50)
        
        # 3. 创建 LLM 客户端
        llm_client = LLMClient(
            api_key=config.openai_api_key,
            base_url=config.openai_base_url,  # 支持 DeepSeek 等兼容服务
            model=config.openai_model,
            temperature=config.openai_temperature,
            max_tokens=config.openai_max_tokens
        )
        
        # 4. 检查是否有历史会话
        storage = FileStorage()
        latest_session = storage.get_latest_session_id()
        resume_session = None
        
        if latest_session:
            print(f"\n💡 发现上次会话: {latest_session}")
            print("   [1] 继续上次的对话(AI会记住之前的内容)")
            print("   [2] 开始新的对话")
            
            choice = input("\n请选择 (1/2, 默认为1): ").strip()
            
            if choice == "" or choice == "1":
                resume_session = latest_session
                print(f"✅ 将恢复会话: {latest_session}\n")
                logger.info(f"恢复会话: {latest_session}")
            else:
                print("✅ 开始新会话\n")
                logger.info("开始新会话")
        
        # 5. 创建并运行 CLI 界面(启用Agent模式)
        cli = CLIInterface(
            llm_client=llm_client,
            system_prompt=config.system_prompt,
            storage=storage,
            resume_session=resume_session,  # 传入要恢复的会话ID
            use_agent=True  # 启用Agent模式,支持Function Calling
        )
        
        print("🔧 功能增强: 已启用天气查询功能!")
        print("   你可以问我: '今天天气怎么样?' 或 '上海的天气如何?'\n")
        
        cli.run()
        
        logger.info("AI Agent 正常退出")
        
    except KeyboardInterrupt:
        # 用户按 Ctrl+C 中断程序
        print("\n\n👋 用户中断,程序退出")
        sys.exit(0)
        
    except Exception as e:
        # 捕获所有未预期的异常,避免程序崩溃
        print(f"\n❌ 程序发生错误: {e}")
        print("请检查日志文件获取详细信息")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    """
    Python 程序入口点
    
    当直接运行此文件时(python main.py),会执行 main() 函数
    当作为模块导入时,不会执行 main()
    """
    main()
