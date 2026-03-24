# 对话历史持久化功能说明

## 📝 功能概述

现在你的 AI Agent 具有**长期记忆**能力!每次对话都会自动保存到磁盘,下次启动时可以查看历史记录。

## ✨ 核心特性

- ✅ **自动保存**: 每轮对话后立即保存,意外退出也不会丢失数据
- ✅ **独立会话**: 每次启动创建新会话,便于管理
- ✅ **JSON格式**: 人类可读,支持中文和特殊字符
- ✅ **原子写入**: 防止写入过程中崩溃导致文件损坏
- ✅ **历史查看**: 提供工具脚本查看和管理历史对话

## 📁 文件存储结构

```
agent_my/
├── data/
│   └── conversations/           # 对话历史目录
│       ├── 20260324_103045.json # 会话1
│       ├── 20260324_114523.json # 会话2
│       └── ...
└── view_history.py              # 历史查看工具
```

## 📦 JSON文件示例

```json
{
  "session_id": "20260324_103045",
  "created_at": "2026-03-24T10:30:45.123456",
  "updated_at": "2026-03-24T10:45:30.654321",
  "messages": [
    {
      "role": "system",
      "content": "你是一个智能助手...",
      "timestamp": "2026-03-24T10:30:45.123456"
    },
    {
      "role": "user",
      "content": "你好",
      "timestamp": "2026-03-24T10:31:00.234567"
    },
    {
      "role": "assistant",
      "content": "你好!我是AI助手...",
      "timestamp": "2026-03-24T10:31:02.345678"
    }
  ]
}
```

## 🚀 使用方法

### 1. 正常使用(自动保存)

```bash
# 启动Agent
python main.py

# 进行对话...
💬 You: 你好
🤖 AI: 你好!很高兴见到你...

# 退出时自动保存
💬 You: exit
👋 再见!
💾 对话已保存 (5 条消息)
```

### 2. 查看历史会话列表

```bash
python view_history.py
```

**输出示例**:
```
               💬 对话历史列表
┏━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━┓
┃ 序号 ┃ 会话ID          ┃ 创建时间           ┃ 消息数 ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━┩
│ 1    │ 20260324_114523 │ 2026-03-24 11:45:23 │ 12    │
│ 2    │ 20260324_103045 │ 2026-03-24 10:30:45 │ 8     │
└──────┴─────────────────┴─────────────────────┴───────┘

💡 提示: 使用 'python view_history.py <会话ID>' 查看详情
```

### 3. 查看指定会话详情

```bash
python view_history.py 20260324_114523
```

**输出示例**:
```
╭─────────────────── 📂 会话详情 ───────────────────╮
│ 会话ID: 20260324_114523                          │
│ 创建时间: 2026-03-24 11:45:23                    │
│ 消息数量: 12                                      │
╰──────────────────────────────────────────────────╯

💬 USER (2026-03-24 11:45:30)
╭──────────────────────────────────────────────────╮
│ 解释一下Python装饰器                              │
╰──────────────────────────────────────────────────╯

🤖 ASSISTANT (2026-03-24 11:45:32)
╭──────────────────────────────────────────────────╮
│ 装饰器是Python的一个强大特性...                   │
│ (完整回复内容)                                    │
╰──────────────────────────────────────────────────╯
```

## 🔧 技术实现细节

### 核心组件

1. **`src/storage/models.py`**: 数据模型定义
   - `Message`: 单条消息(角色、内容、时间戳)
   - `Conversation`: 对话会话(会话ID、消息列表)

2. **`src/storage/file_storage.py`**: 存储层实现
   - `save_conversation()`: 保存对话到JSON文件
   - `load_conversation()`: 加载指定会话
   - `list_conversations()`: 列出所有会话摘要

3. **`src/cli/interface.py`**: CLI界面(已修改)
   - 每轮对话后自动调用 `save_conversation()`
   - 退出时保存最终状态

### 数据流

```
用户输入 "你好"
    ↓
CLIInterface.conversation.add_message("user", "你好")
    ↓
调用 LLM API 获取回复
    ↓
CLIInterface.conversation.add_message("assistant", "回复内容")
    ↓
FileStorage.save_conversation(conversation)
    ↓
写入 data/conversations/20260324_HHMMSS.json
```

### 关键设计

#### 1. **原子写入**
```python
# 先写入临时文件
temp_path = file_path.with_suffix('.tmp')
with temp_path.open('w') as f:
    json.dump(data, f)

# 原子性重命名(覆盖旧文件)
temp_path.replace(file_path)
```

**好处**: 即使写入过程中程序崩溃,旧文件不会被损坏。

#### 2. **UTF-8编码**
```python
json.dump(data, f, ensure_ascii=False, encoding='utf-8')
```

**好处**: 正确处理中文、emoji等字符。

#### 3. **Pydantic模型验证**
```python
conversation = Conversation(**data)  # 自动验证数据格式
```

**好处**: 加载时自动检查数据完整性,损坏的文件会被跳过。

## 🎯 下一步增强(可选)

### 1. 恢复上下文继续对话
修改 `CLIInterface.__init__` 支持加载历史会话:

```python
def __init__(self, llm_client, system_prompt, storage=None, resume_session=None):
    if resume_session:
        # 加载指定会话
        self.conversation = storage.load_conversation(resume_session)
        # 恢复消息到self.messages
        for msg in self.conversation.messages:
            self.messages.append(Message(msg.role, msg.content))
    else:
        # 创建新会话
        self.conversation = Conversation(session_id=...)
```

### 2. 搜索功能
```python
def search_conversations(keyword: str) -> List[dict]:
    """搜索包含关键词的会话"""
    results = []
    for file in storage_dir.glob("*.json"):
        conversation = load_conversation(file.stem)
        for msg in conversation.messages:
            if keyword in msg.content:
                results.append({
                    "session_id": conversation.session_id,
                    "message": msg.content
                })
    return results
```

### 3. 导出为Markdown
```python
def export_to_markdown(session_id: str, output_file: str):
    """导出对话为Markdown格式"""
    conversation = load_conversation(session_id)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"# 对话记录: {session_id}\n\n")
        for msg in conversation.messages:
            f.write(f"## {msg.role.upper()}\n")
            f.write(f"{msg.content}\n\n")
```

## 📚 相关文档

- **规格说明**: `specs/002-conversation-persistence/spec.md`
- **项目宪章**: `docs/project-constitution.md`
- **DeepSeek配置**: `docs/deepseek-setup-guide.md`

## 🐛 故障排查

### 问题1: 保存失败 "Permission Denied"

**原因**: 目录没有写权限

**解决**:
```bash
# Windows
icacls data /grant Users:F

# Linux/Mac
chmod -R 755 data/
```

### 问题2: JSON文件损坏

**现象**: 加载时报错 "JSONDecodeError"

**解决**:
- 系统会自动跳过损坏的文件
- 检查日志文件 `logs/agent.log` 查看详情
- 手动删除损坏的 `.json` 文件

### 问题3: 中文显示乱码

**原因**: 终端编码设置问题

**解决**:
```bash
# Windows PowerShell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# 或在代码中设置
import sys
sys.stdout.reconfigure(encoding='utf-8')
```

## 💡 最佳实践

1. **定期备份**: 将 `data/conversations/` 目录定期备份到云端
2. **清理旧记录**: 定期删除不需要的历史会话,避免占用过多空间
3. **隐私保护**: `data/` 目录已在 `.gitignore` 中,不会提交到Git

---

**更新日期**: 2026-03-24  
**作者**: AI Agent Learning Project
