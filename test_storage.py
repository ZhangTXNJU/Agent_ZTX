"""
对话持久化功能测试

验证保存和加载功能是否正常工作
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.storage import FileStorage, Conversation
from rich.console import Console

console = Console()


def test_save_and_load():
    """测试保存和加载功能"""
    
    console.print("[bold blue]🧪 测试1: 保存和加载对话[/bold blue]")
    
    # 1. 创建存储实例
    storage = FileStorage()
    console.print("✅ 创建存储实例")
    
    # 2. 创建测试会话
    conversation = Conversation(session_id="test_20260324_120000")
    conversation.add_message("system", "你是一个测试助手")
    conversation.add_message("user", "你好")
    conversation.add_message("assistant", "你好!我是测试回复")
    console.print(f"✅ 创建测试会话 (消息数: {conversation.get_message_count()})")
    
    # 3. 保存对话
    storage.save_conversation(conversation)
    console.print("✅ 保存对话到磁盘")
    
    # 4. 加载对话
    loaded = storage.load_conversation("test_20260324_120000")
    console.print(f"✅ 从磁盘加载对话 (消息数: {loaded.get_message_count()})")
    
    # 5. 验证数据一致性
    assert loaded.session_id == conversation.session_id
    assert loaded.get_message_count() == conversation.get_message_count()
    assert loaded.messages[1].content == "你好"
    assert loaded.messages[2].content == "你好!我是测试回复"
    console.print("✅ 数据验证通过\n")


def test_list_conversations():
    """测试列出会话功能"""
    
    console.print("[bold blue]🧪 测试2: 列出所有会话[/bold blue]")
    
    storage = FileStorage()
    
    # 创建多个测试会话
    for i in range(3):
        conv = Conversation(session_id=f"test_session_{i}")
        conv.add_message("user", f"测试消息 {i}")
        conv.add_message("assistant", f"回复 {i}")
        storage.save_conversation(conv)
    
    console.print("✅ 创建3个测试会话")
    
    # 列出所有会话
    conversations = storage.list_conversations()
    console.print(f"✅ 找到 {len(conversations)} 个会话")
    
    # 验证最新的在前面
    if len(conversations) >= 2:
        assert conversations[0]["updated_at"] >= conversations[1]["updated_at"]
        console.print("✅ 会话按时间倒序排列\n")


def test_utf8_support():
    """测试中文和特殊字符支持"""
    
    console.print("[bold blue]🧪 测试3: UTF-8支持(中文/emoji)[/bold blue]")
    
    storage = FileStorage()
    
    # 创建包含中文和emoji的会话
    conversation = Conversation(session_id="test_utf8")
    conversation.add_message("user", "你好👋,请解释装饰器🎨")
    conversation.add_message("assistant", "装饰器是Python的强大特性...")
    
    # 保存和加载
    storage.save_conversation(conversation)
    loaded = storage.load_conversation("test_utf8")
    
    # 验证中文和emoji完整
    assert "你好👋" in loaded.messages[0].content
    assert "装饰器" in loaded.messages[1].content
    console.print("✅ 中文和emoji正确保存和加载\n")


def cleanup_test_data():
    """清理测试数据"""
    console.print("[bold yellow]🧹 清理测试数据[/bold yellow]")
    
    storage = FileStorage()
    test_sessions = [
        "test_20260324_120000",
        "test_session_0",
        "test_session_1",
        "test_session_2",
        "test_utf8"
    ]
    
    for session_id in test_sessions:
        if storage.delete_conversation(session_id):
            console.print(f"✅ 删除: {session_id}")


def main():
    """运行所有测试"""
    console.print("\n[bold green]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold green]")
    console.print("[bold green]  对话持久化功能测试  [/bold green]")
    console.print("[bold green]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold green]\n")
    
    try:
        test_save_and_load()
        test_list_conversations()
        test_utf8_support()
        
        console.print("[bold green]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold green]")
        console.print("[bold green]  ✅ 所有测试通过!  [/bold green]")
        console.print("[bold green]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold green]\n")
        
        # 清理测试数据
        cleanup_test_data()
        
    except Exception as e:
        console.print(f"\n[bold red]❌ 测试失败: {e}[/bold red]")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
