"""
CLI 格式化器

使用 rich 库美化终端输出

作者: AI Agent Learning Project
日期: 2026-03-23
"""

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown


class CLIFormatter:
    """CLI 输出格式化器"""
    
    def __init__(self):
        """初始化控制台"""
        self.console = Console()
    
    def print_welcome(self):
        """打印欢迎消息"""
        welcome_text = """
# 🤖 AI Agent 欢迎你!

**输入你的问题开始对话**

输入 `exit`, `quit` 或 `再见` 退出程序
        """
        self.console.print(Panel(
            Markdown(welcome_text),
            title="AI Agent",
            border_style="blue"
        ))
    
    def print_user_input(self, text: str):
        """打印用户输入"""
        self.console.print(f"\n[bold cyan]You:[/bold cyan] {text}")
    
    def print_assistant_reply(self, text: str):
        """打印助手回复"""
        self.console.print(f"\n[bold green]Agent:[/bold green] {text}\n")
    
    def print_error(self, message: str):
        """打印错误消息"""
        self.console.print(f"\n[bold red]❌ 错误:[/bold red] {message}\n")
    
    def print_info(self, message: str):
        """打印信息"""
        self.console.print(f"[dim]{message}[/dim]")
