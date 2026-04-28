# Data Model: Web Multi-User Architecture

**Feature**: 005-web-multiuser-architecture  
**Created**: 2026-03-26  
**Purpose**: 定义Web应用的核心实体、属性、关系和验证规则

---

## 概览

本文档定义三个核心实体：

1. **WebSession（会话）**: 代表单个用户与智能体的交互会话
2. **Message（消息）**: 用户或智能体发送的单条消息
3. **CacheEntry（缓存条目）**: 外部API调用结果的缓存

---

## 实体定义

### 1. WebSession（会话）

**用途**: 跟踪单个用户的会话状态，隔离不同用户的对话

**属性**:

| 字段名 | 类型 | 必需 | 说明 | 验证规则 |
|--------|------|------|------|----------|
| session_id | string (UUID) | 是 | 会话唯一标识符 | UUID v4格式 |
| created_at | datetime (ISO 8601) | 是 | 会话创建时间 | UTC时间戳 |
| last_active_at | datetime (ISO 8601) | 是 | 最后活跃时间（用于判断超时） | UTC时间戳 |
| message_count | integer | 是 | 当前会话的消息总数 | ≥ 0, ≤ 100 |
| metadata | object | 否 | 扩展元数据（如用户代理、IP等） | JSON对象 |

**状态转换**:

```
[创建] → [活跃] → [过期/删除]
  ↓         ↓
  ├─ 首次创建（created_at = now）
  ├─ 每次交互更新（last_active_at = now）
  └─ 24小时无活动 → 自动过期
```

**存储方案**: Redis Hash结构

```redis
HSET session:{session_id} created_at "2026-03-26T10:00:00Z"
HSET session:{session_id} last_active_at "2026-03-26T10:30:00Z"
HSET session:{session_id} message_count "5"
EXPIRE session:{session_id} 86400  # 24小时TTL
```

**业务规则**:

- BR-001: 单个会话最多保留100条消息（超出时删除最旧的消息）
- BR-002: 会话在24小时无活动后自动过期（Redis TTL实现）
- BR-003: 每次用户发送消息时更新`last_active_at`和`message_count`

---

### 2. Message（消息）

**用途**: 表示对话中的单条消息（用户、智能体或工具）

**属性**:

| 字段名 | 类型 | 必需 | 说明 | 验证规则 |
|--------|------|------|------|----------|
| message_id | string (UUID) | 是 | 消息唯一标识符 | UUID v4格式 |
| session_id | string (UUID) | 是 | 所属会话ID（外键） | 有效的session_id |
| role | string (enum) | 是 | 消息角色 | "user" \| "assistant" \| "tool" |
| content | string | 是 | 消息内容 | 长度1-10000字符 |
| timestamp | datetime (ISO 8601) | 是 | 消息发送时间 | UTC时间戳 |
| tool_calls | array | 否 | 工具调用信息（仅assistant角色） | JSON数组 |
| tool_call_id | string | 否 | 关联的tool_call ID（仅tool角色） | 字符串 |

**枚举类型**:

```python
# MessageRole枚举
class MessageRole(str, Enum):
    USER = "user"        # 用户发送的消息
    ASSISTANT = "assistant"  # 智能体回复
    TOOL = "tool"        # 工具执行结果
```

**关系**:

- **多对一**: 多个Message属于一个WebSession
- **一对多**: 一个assistant消息可以包含多个tool_calls
- **一对一**: 一个tool消息对应一个tool_call_id

**存储方案**: Redis List结构（每个会话独立的消息列表）

```redis
# 添加消息（保持最近100条）
LPUSH messages:{session_id} '{"message_id":"xxx","role":"user","content":"...","timestamp":"..."}'
LTRIM messages:{session_id} 0 99  # 只保留最近100条

# 读取消息历史
LRANGE messages:{session_id} 0 -1
```

**业务规则**:

- BR-004: 用户消息（role=user）的content不能为空
- BR-005: 智能体消息（role=assistant）可以包含tool_calls字段
- BR-006: 工具消息（role=tool）必须包含tool_call_id和对应的执行结果
- BR-007: 消息按时间戳倒序排列（最新消息在前）

---

### 3. CacheEntry（缓存条目）

**用途**: 缓存外部API调用结果，减少重复请求

**属性**:

| 字段名 | 类型 | 必需 | 说明 | 验证规则 |
|--------|------|------|------|----------|
| cache_key | string | 是 | 缓存键（如"weather:北京"） | 非空字符串 |
| value | string | 是 | 缓存值（序列化的JSON） | 有效JSON |
| created_at | datetime (ISO 8601) | 是 | 缓存创建时间 | UTC时间戳 |
| ttl | integer | 是 | 生存时间（秒） | > 0 |

**缓存键设计**:

```
cache:weather:{city_name}    # 天气查询缓存
cache:llm:{hash}             # LLM响应缓存（如果需要）
```

**存储方案**: Redis String结构

```redis
SET cache:weather:北京 '{"temperature":"15°C","weather":"晴"}' EX 3600  # 1小时TTL
```

**业务规则**:

- BR-008: 天气查询缓存有效期为1小时（3600秒）
- BR-009: 缓存键包含查询参数的完整信息（如城市名）
- BR-010: 缓存未命中时调用外部API并更新缓存

---

## 实体关系图

```
┌─────────────────┐
│   WebSession    │
│                 │
│ - session_id    │───┐
│ - created_at    │   │
│ - last_active_at│   │ 1:N
│ - message_count │   │
└─────────────────┘   │
                      │
                      ▼
               ┌─────────────────┐
               │     Message     │
               │                 │
               │ - message_id    │
               │ - session_id    │◄──── 外键
               │ - role          │
               │ - content       │
               │ - timestamp     │
               │ - tool_calls    │
               │ - tool_call_id  │
               └─────────────────┘

┌─────────────────┐
│   CacheEntry    │  (独立，不直接关联Session或Message)
│                 │
│ - cache_key     │
│ - value         │
│ - created_at    │
│ - ttl           │
└─────────────────┘
```

---

## Redis数据结构总览

### 键命名约定

| 模式 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `session:{session_id}` | Hash | 会话元数据 | `session:a1b2c3d4-...` |
| `messages:{session_id}` | List | 消息历史（最近100条） | `messages:a1b2c3d4-...` |
| `cache:{category}:{key}` | String | 缓存数据 | `cache:weather:北京` |
| `rate_limit:{session_id}` | String | 速率限制计数器 | `rate_limit:a1b2c3d4-...` |

### 过期策略

| 键类型 | TTL | 说明 |
|--------|-----|------|
| session键 | 24小时 | 会话超时自动清理 |
| messages键 | 24小时 | 跟随session过期 |
| cache:weather键 | 1小时 | 天气数据定期更新 |
| rate_limit键 | 1分钟 | 请求频率限制窗口 |

---

## Pydantic模型定义

根据上述实体设计，后端使用以下Pydantic模型进行数据验证：

### src/web/models/session.py

```python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict
from uuid import UUID

class WebSession(BaseModel):
    """Web会话实体模型"""
    session_id: UUID = Field(..., description="会话唯一标识符")
    created_at: datetime = Field(..., description="会话创建时间（UTC）")
    last_active_at: datetime = Field(..., description="最后活跃时间（UTC）")
    message_count: int = Field(0, ge=0, le=100, description="消息总数（0-100）")
    metadata: Optional[Dict] = Field(None, description="扩展元数据")

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "created_at": "2026-03-26T10:00:00Z",
                "last_active_at": "2026-03-26T10:30:00Z",
                "message_count": 5,
                "metadata": {"user_agent": "Mozilla/5.0"}
            }
        }
```

### src/web/models/message.py

```python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict
from enum import Enum
from uuid import UUID

class MessageRole(str, Enum):
    """消息角色枚举"""
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"

class Message(BaseModel):
    """消息实体模型"""
    message_id: UUID = Field(..., description="消息唯一标识符")
    session_id: UUID = Field(..., description="所属会话ID")
    role: MessageRole = Field(..., description="消息角色")
    content: str = Field(..., min_length=1, max_length=10000, description="消息内容")
    timestamp: datetime = Field(..., description="消息时间戳（UTC）")
    tool_calls: Optional[List[Dict]] = Field(None, description="工具调用信息（仅assistant）")
    tool_call_id: Optional[str] = Field(None, description="关联的tool_call ID（仅tool）")

    class Config:
        json_schema_extra = {
            "example": {
                "message_id": "msg-123456",
                "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "role": "user",
                "content": "北京的天气怎么样？",
                "timestamp": "2026-03-26T10:00:00Z"
            }
        }
```

---

## 数据验证规则总结

| 实体 | 字段 | 验证规则 | 错误处理 |
|------|------|----------|----------|
| WebSession | session_id | UUID v4格式 | 422 Unprocessable Entity |
| WebSession | message_count | 0 ≤ count ≤ 100 | 自动裁剪历史 |
| Message | content | 1-10000字符 | 422 + 错误提示 |
| Message | role | 枚举值（user/assistant/tool） | 422 + 错误提示 |
| CacheEntry | cache_key | 非空字符串 | 500 Internal Error |

---

## 数据迁移路径

虽然当前不使用关系数据库，但为未来迁移预留设计：

### 未来数据库Schema（PostgreSQL参考）

```sql
-- 会话表
CREATE TABLE web_sessions (
    session_id UUID PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    last_active_at TIMESTAMP WITH TIME ZONE NOT NULL,
    message_count INTEGER DEFAULT 0,
    metadata JSONB
);

-- 消息表
CREATE TABLE messages (
    message_id UUID PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES web_sessions(session_id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'tool')),
    content TEXT NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    tool_calls JSONB,
    tool_call_id VARCHAR(255)
);

CREATE INDEX idx_messages_session ON messages(session_id, timestamp DESC);
```

**迁移策略**: 
- 使用Redis作为热数据存储（最近24小时）
- 定期将过期会话归档到PostgreSQL（如果未来需要）
- 保持Pydantic模型不变，只修改存储层实现

---

## 下一步行动

- [x] Phase 1.1完成：数据模型定义
- [ ] Phase 1.2待办：生成API契约（`contracts/api.yaml`）
- [ ] Phase 1.3待办：生成WebSocket协议（`contracts/websocket.md`）
- [ ] Phase 1.4待办：生成快速启动指南（`quickstart.md`）
