"""
对话历史查看工具

用于查看和管理对话历史记录
作者: AI Agent Learning Project
日期: 2026-03-24
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.storage import FileStorage
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown


def list_conversations():
    """列出所有对话会话"""
    console = Console()
    storage = FileStorage()
    
    conversations = storage.list_conversations(limit=20)
    
    if not conversations:
        console.print("[yellow]📭 还没有对话历史[/yellow]")
        return
    
    # 创建表格
    table = Table(title="💬 对话历史列表", show_header=True, header_style="bold magenta")
    table.add_column("序号", style="dim", width=6)
    table.add_column("会话ID", style="cyan")
    table.add_column("创建时间", style="green")
    table.add_column("消息数", justify="right", style="yellow")
    
    for idx, conv in enumerate(conversations, 1):
        table.add_row(
            str(idx),
            conv["session_id"],
            conv["created_at"][:19],  # 截取到秒
            str(conv["message_count"])
        )
    
    console.print(table)
    console.print(f"\n[dim]💡 提示: 使用 'python view_history.py <会话ID>' 查看详情[/dim]")


def view_conversation(session_id: str):
    """查看指定会话的详细内容"""
    console = Console()
    storage = FileStorage()
    
    conversation = storage.load_conversation(session_id)
    
    if not conversation:
        console.print(f"[red]❌ 会话 {session_id} 不存在[/red]")
        return
    
    # 显示会话信息
    console.print(Panel(
        f"[bold]会话ID:[/bold] {conversation.session_id}\n"
        f"[bold]创建时间:[/bold] {conversation.created_at}\n"
        f"[bold]消息数量:[/bold] {conversation.get_message_count()}",
        title="📂 会话详情",
        border_style="blue"
    ))
    
    console.print()
    
    # 显示每条消息
    for idx, msg in enumerate(conversation.messages, 1):
        if msg.role == "system":
            icon = "⚙️"
            style = "dim italic"
        elif msg.role == "user":
            icon = "💬"
            style = "cyan"
        else:  # assistant
            icon = "🤖"
            style = "green"
        
        console.print(f"\n{icon} [bold {style}]{msg.role.upper()}[/bold {style}] ({msg.timestamp})")
        console.print(Panel(msg.content, border_style=style))


def main():
    """主函数"""
    if len(sys.argv) == 1:
        # 没有参数,列出所有会话
        list_conversations()
    else:
        # 有参数,查看指定会话
        session_id = sys.argv[1]
        view_conversation(session_id)


if __name__ == "__main__":
    main()
