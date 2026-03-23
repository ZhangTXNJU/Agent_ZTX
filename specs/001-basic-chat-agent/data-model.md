# Data Model: 基础对话 Agent

**Feature**: 001-basic-chat-agent  
**Created**: 2026-03-23  
**Purpose**: 定义核心数据结构和实体关系

---

## 核心实体

### 1. Message (消息)

**描述**: 代表对话中的单条消息,是最基本的数据单元。

**字段定义**:
```python
from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime

class Message(BaseModel):
    """
    消息数据模型
    
    用于表示对话中的单条消息,包含角色、内容和时间戳。
    """
    role: Literal["system", "user", "assistant"] = Field(
        ...,
        description="消息角色: system(系统提示), user(用户), assistant(AI助手)"
    )
    content: str = Field(
        ...,
        min_length=1,
        description="消息内容,不能为空"
    )
    timestamp: Optional[datetime] = Field(
        default=None,
        description="消息时间戳,system消息无时间戳"
    )
    token_count: Optional[int] = Field(
        default=None,
        ge=0,
        description="消息的Token数量(可选)"
    )
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
```

**验证规则**:
- `role` 必须是 "system", "user", "assistant" 之一
- `content` 不能为空字符串
- `token_count` 如果提供,必须 >= 0

**使用示例**:
```python
# 创建用户消息
user_msg = Message(
    role="user",
    content="你好,请介绍一下你自己",
    timestamp=datetime.now()
)

# 创建 system 消息
system_msg = Message(
    role="system",
    content="你是一个智能助手,帮助用户学习AI知识"
)
```

---

### 2. Conversation (对话)

**描述**: 代表一次完整的用户与 Agent 交互会话,包含多条消息。

**字段定义**:
```python
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

class Conversation(BaseModel):
    """
    对话会话数据模型
    
    用于管理一次完整的对话会话,包含所有消息历史。
    """
    conversation_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="会话唯一标识符"
    )
    created_at: datetime = Field(
        default_factory=datetime.now,
        description="会话创建时间"
    )
    ended_at: Optional[datetime] = Field(
        default=None,
        description="会话结束时间"
    )
    model: str = Field(
        default="gpt-3.5-turbo",
        description="使用的AI模型"
    )
    messages: List[Message] = Field(
        default_factory=list,
        description="消息列表"
    )
    total_turns: int = Field(
        default=0,
        ge=0,
        description="对话轮数(不含system消息)"
    )
    total_tokens: Optional[int] = Field(
        default=None,
        ge=0,
        description="累计Token数"
    )
    estimated_cost: Optional[float] = Field(
        default=None,
        ge=0,
        description="估算成本(美元)"
    )
    
    def add_message(self, message: Message) -> None:
        """添加消息到对话"""
        self.messages.append(message)
        if message.role in ["user", "assistant"]:
            self.total_turns = len([m for m in self.messages if m.role != "system"]) // 2
    
    def end_conversation(self) -> None:
        """结束对话"""
        self.ended_at = datetime.now()
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
```

**业务规则**:
- `conversation_id` 自动生成UUID
- `created_at` 自动设置为当前时间
- `total_turns` 计算公式: (user消息数 + assistant消息数) / 2
- `ended_at` 在调用 `end_conversation()` 时设置

**状态转换**:
```
[创建] → [进行中] → [已结束]
   ↓         ↓          ↓
created_at  添加消息   ended_at
```

---

### 3. AgentConfig (配置)

**描述**: Agent 的配置参数,包括 API 密钥、模型参数等。

**字段定义**:
```python
from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import Literal

class AgentConfig(BaseSettings):
    """
    Agent 配置管理
    
    从环境变量或 .env 文件读取配置。
    """
    # OpenAI API 配置
    openai_api_key: str = Field(
        ...,
        description="OpenAI API Key,必填项"
    )
    openai_model: str = Field(
        default="gpt-3.5-turbo",
        description="使用的OpenAI模型"
    )
    openai_temperature: float = Field(
        default=0.7,
        ge=0,
        le=2,
        description="温度参数,控制随机性"
    )
    openai_max_tokens: int = Field(
        default=2000,
        gt=0,
        description="单次回复最大Token数"
    )
    
    # Agent 行为配置
    max_context_turns: int = Field(
        default=10,
        gt=0,
        description="上下文窗口大小(轮数)"
    )
    system_prompt: str = Field(
        default="你是一个智能助手,帮助用户学习AI Agent开发知识。请用清晰易懂的语言回答问题。",
        description="System Prompt"
    )
    
    # 存储配置
    conversation_dir: str = Field(
        default="data/conversations",
        description="对话历史保存目录"
    )
    
    # 日志配置
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO",
        description="日志级别"
    )
    log_dir: str = Field(
        default="logs",
        description="日志文件目录"
    )
    
    @validator("openai_api_key")
    def validate_api_key(cls, v):
        """验证 API Key 格式"""
        if not v or v == "your-openai-api-key-here":
            raise ValueError(
                "请在 .env 文件中设置有效的 OPENAI_API_KEY"
            )
        if not v.startswith("sk-"):
            raise ValueError(
                "OpenAI API Key 格式错误,应该以 'sk-' 开头"
            )
        return v
    
    @validator("openai_model")
    def validate_model(cls, v):
        """验证模型名称"""
        allowed_models = [
            "gpt-3.5-turbo",
            "gpt-4",
            "gpt-4-turbo-preview"
        ]
        if v not in allowed_models:
            raise ValueError(
                f"不支持的模型: {v}。支持的模型: {', '.join(allowed_models)}"
            )
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
```

**配置来源优先级**:
1. 环境变量(最高优先级)
2. `.env` 文件
3. 默认值(最低优先级)

---

## 实体关系图

```
┌─────────────────┐
│  AgentConfig    │ ───── 配置参数
└─────────────────┘
        │
        │ 使用
        ↓
┌─────────────────┐
│  Conversation   │ ───── 一次完整对话
└─────────────────┘
        │
        │ 包含
        ↓
┌─────────────────┐
│    Message      │ ───── 单条消息
│  (1..N 条)      │
└─────────────────┘

关系:
- 1 AgentConfig : N Conversation
- 1 Conversation : N Message (至少1条system消息)
```

---

## 数据流转

### 1. 对话创建流程

```
[用户启动Agent]
    ↓
创建 AgentConfig (从.env读取)
    ↓
创建 Conversation
    ↓
添加 system Message (角色设定)
    ↓
[对话开始]
```

### 2. 消息交互流程

```
[用户输入消息]
    ↓
创建 user Message
    ↓
添加到 Conversation.messages
    ↓
调用 LLM API (传递messages列表)
    ↓
接收 AI 回复
    ↓
创建 assistant Message
    ↓
添加到 Conversation.messages
    ↓
检查上下文窗口大小
    ↓
[如果超过10轮,删除最早的user+assistant对]
    ↓
[等待下一轮输入]
```

### 3. 对话保存流程

```
[用户输入退出命令]
    ↓
调用 Conversation.end_conversation()
    ↓
设置 ended_at 时间戳
    ↓
生成文件名: conversation_{timestamp}_{id}.json
    ↓
序列化 Conversation 为 JSON
    ↓
保存到 {conversation_dir}/{filename}
    ↓
[程序退出]
```

---

## 存储格式

### JSON 文件结构示例

```json
{
  "conversation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "created_at": "2026-03-23T14:30:22.123456+08:00",
  "ended_at": "2026-03-23T14:45:10.654321+08:00",
  "model": "gpt-3.5-turbo",
  "messages": [
    {
      "role": "system",
      "content": "你是一个智能助手,帮助用户学习AI Agent开发知识。",
      "timestamp": null,
      "token_count": null
    },
    {
      "role": "user",
      "content": "你好,请介绍一下你自己",
      "timestamp": "2026-03-23T14:30:22.123456+08:00",
      "token_count": 12
    },
    {
      "role": "assistant",
      "content": "你好!我是一个智能助手...",
      "timestamp": "2026-03-23T14:30:24.987654+08:00",
      "token_count": 45
    }
  ],
  "total_turns": 1,
  "total_tokens": 57,
  "estimated_cost": 0.000114
}
```

### 文件命名规范

```
conversation_YYYY-MM-DD_HHMMSS_<uuid前6位>.json

示例:
conversation_2026-03-23_143022_a1b2c3.json
```

---

## 数据验证规则

### Message 验证
- [x] role 必须是 ["system", "user", "assistant"] 之一
- [x] content 不能为空字符串
- [x] content 长度不超过 4000 字符(防止超Token)
- [x] timestamp 必须是有效的ISO 8601格式

### Conversation 验证
- [x] conversation_id 必须是有效的UUID格式
- [x] created_at <= ended_at (如果ended_at不为空)
- [x] messages 至少包含1条system消息
- [x] total_turns 必须 >= 0
- [x] total_turns = (user消息数 + assistant消息数) / 2

### AgentConfig 验证
- [x] openai_api_key 格式: sk-开头
- [x] openai_temperature 范围: [0, 2]
- [x] openai_max_tokens > 0
- [x] max_context_turns > 0
- [x] log_level 必须是 ["DEBUG", "INFO", "WARNING", "ERROR"] 之一

---

## 数据迁移策略

### 版本 1.0.0 (当前)
- 基础数据模型
- JSON 文件存储
- 无数据库依赖

### 未来扩展 (v2.0+)
- 添加 ConversationMetadata 实体(标签、分类)
- 添加 User 实体(多用户支持)
- 添加 Token 使用统计
- 迁移到 SQLite/PostgreSQL

**迁移原则**:
- 保持向后兼容
- 提供 JSON → DB 的导入工具
- 使用 Alembic 管理数据库迁移

---

## 性能考虑

### 内存管理
- 使用 `collections.deque(maxlen=20)` 限制内存中的消息数量
- 旧消息及时移除,避免内存泄漏

### 文件 I/O
- 对话结束时一次性写入,避免频繁I/O
- 使用 `ensure_ascii=False` 减少JSON文件大小
- 异步保存(可选,未来优化)

### Token 计算
- 使用 `tiktoken` 库准确计算Token数
- 缓存system prompt的Token数
- 超过模型限制前预警

---

## 测试数据

### 单元测试用例

```python
# 测试 Message 创建
def test_create_message():
    msg = Message(role="user", content="Hello", timestamp=datetime.now())
    assert msg.role == "user"
    assert msg.content == "Hello"

# 测试 Conversation 添加消息
def test_add_message_to_conversation():
    conv = Conversation()
    conv.add_message(Message(role="system", content="System prompt"))
    conv.add_message(Message(role="user", content="Hi", timestamp=datetime.now()))
    assert len(conv.messages) == 2
    assert conv.total_turns == 0  # 只有1条user消息,未完成一轮

# 测试 AgentConfig 验证
def test_invalid_api_key():
    with pytest.raises(ValueError):
        AgentConfig(openai_api_key="invalid-key")
```

---

## 总结

**核心实体**: Message, Conversation, AgentConfig  
**关系**: AgentConfig → Conversation → Message (1:N:N)  
**存储**: JSON 文件(data/conversations/)  
**验证**: Pydantic 自动验证 + 自定义validator  

**下一步**: 进入 Phase 1 - 生成 quickstart.md
