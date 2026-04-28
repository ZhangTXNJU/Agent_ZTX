# WebSocket Protocol: Web Multi-User Architecture

**Feature**: 005-web-multiuser-architecture  
**Created**: 2026-03-26  
**Purpose**: 定义前后端WebSocket通信协议

---

## 连接流程

### 1. 建立连接

**客户端发起**:
```
GET ws://localhost:8000/ws/{session_id}
```

**服务器响应**:
- **成功 (101 Switching Protocols)**: WebSocket连接建立
- **失败 (4** 00/404)**: 无效的session_id或服务器错误

**示例**:
```javascript
// 前端JavaScript
const sessionId = 'a1b2c3d4-e5f6-7890-abcd-ef1234567890';
const ws = new WebSocket(`ws://localhost:8000/ws/${sessionId}`);
```

---

## 消息格式

所有消息均使用JSON格式，包含`type`字段标识消息类型。

### 基础消息结构

```json
{
  "type": "message_type",  // 必需：消息类型
  "payload": {},           // 必需：消息载荷（内容因type而异）
  "timestamp": "2026-03-26T10:00:00Z"  // 可选：消息时间戳
}
```

---

## 客户端 → 服务器消息

### 1. 用户消息 (user_message)

用户发送问题或指令给智能体。

```json
{
  "type": "user_message",
  "payload": {
    "content": "北京的天气怎么样？"
  }
}
```

**字段说明**:
| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| content | string | 是 | 用户输入的文本内容（1-10000字符） |

**服务器响应**: 触发智能体处理流程，返回一系列`assistant_message`和`tool_status`消息。

---

### 2. 心跳响应 (pong)

响应服务器的ping消息，保持连接活跃。

```json
{
  "type": "pong"
}
```

**触发时机**: 收到服务器的`ping`消息后立即发送。

---

## 服务器 → 客户端消息

### 1. 智能体回复 (assistant_message)

智能体的文本回复（流式或完整）。

**流式响应（逐字显示）**:
```json
{
  "type": "assistant_message",
  "payload": {
    "content": "北京今天",  // 流式片段
    "is_final": false,      // false表示未完成
    "message_id": "msg-123456"
  }
}
```

**最终响应**:
```json
{
  "type": "assistant_message",
  "payload": {
    "content": "北京今天天气晴，温度15°C。",
    "is_final": true,       // true表示完成
    "message_id": "msg-123456",
    "tool_calls": [...]      // 如果调用了工具
  }
}
```

**字段说明**:
| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| content | string | 是 | 智能体回复内容（流式或完整） |
| is_final | boolean | 是 | 是否为最终完整消息 |
| message_id | string | 是 | 消息唯一标识符 |
| tool_calls | array | 否 | 工具调用信息（如果有） |

---

### 2. 工具执行状态 (tool_status)

智能体调用工具时的状态通知。

```json
{
  "type": "tool_status",
  "payload": {
    "tool_name": "get_weather",
    "status": "running",  // running | completed | error
    "message": "正在查询北京的天气..."
  }
}
```

**字段说明**:
| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| tool_name | string | 是 | 工具名称（如"get_weather"） |
| status | string | 是 | 状态：running（运行中）\| completed（完成）\| error（错误） |
| message | string | 否 | 给用户的状态描述 |

---

### 3. 错误消息 (error)

处理过程中的错误通知。

```json
{
  "type": "error",
  "payload": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "请求过快，请稍后再试",
    "details": "您已超过每分钟10次的请求限制"
  }
}
```

**常见错误码**:
| 错误码 | 说明 | 用户操作 |
|--------|------|----------|
| RATE_LIMIT_EXCEEDED | 超过速率限制 | 等待后重试 |
| SESSION_NOT_FOUND | 会话不存在 | 刷新页面创建新会话 |
| LLM_API_ERROR | LLM服务错误 | 稍后重试 |
| INVALID_INPUT | 输入验证失败 | 检查输入格式 |

---

### 4. 心跳请求 (ping)

服务器定期发送，检测连接是否活跃。

```json
{
  "type": "ping"
}
```

**客户端应答**: 必须在30秒内回复`pong`消息。

---

### 5. 连接关闭通知 (close)

服务器主动关闭连接前的通知。

```json
{
  "type": "close",
  "payload": {
    "reason": "session_expired",  // 原因：session_expired | server_shutdown
    "message": "会话已过期，请刷新页面"
  }
}
```

---

## 完整交互示例

### 场景：用户查询天气

```mermaid
sequenceDiagram
    participant Client as 前端
    participant Server as 后端
    participant Agent as Agent引擎
    participant Tool as 天气工具

    Client->>Server: WebSocket连接 /ws/{session_id}
    Server-->>Client: 连接成功(101)

    Client->>Server: {"type":"user_message","payload":{"content":"北京天气"}}
    
    Server->>Agent: 调用executor.run()
    
    Server-->>Client: {"type":"tool_status","payload":{"tool_name":"get_weather","status":"running"}}
    
    Agent->>Tool: 执行get_weather("北京")
    Tool-->>Agent: 返回结果
    
    Server-->>Client: {"type":"tool_status","payload":{"status":"completed"}}
    
    Server-->>Client: {"type":"assistant_message","payload":{"content":"北京","is_final":false}}
    Server-->>Client: {"type":"assistant_message","payload":{"content":"今天天气晴","is_final":false}}
    Server-->>Client: {"type":"assistant_message","payload":{"content":"，温度15°C。","is_final":true}}

    Note over Client,Server: 每30秒心跳
    Server-->>Client: {"type":"ping"}
    Client->>Server: {"type":"pong"}
```

---

## 错误处理

### 客户端重连机制

```javascript
// 伪代码
let reconnectAttempts = 0;
const MAX_RECONNECT = 5;

ws.onclose = (event) => {
  if (reconnectAttempts < MAX_RECONNECT) {
    setTimeout(() => {
      reconnectAttempts++;
      connectWebSocket();  // 重连
    }, 2000 * reconnectAttempts);  // 指数退避
  } else {
    alert("连接断开，请刷新页面");
  }
};

ws.onerror = (error) => {
  console.error("WebSocket错误:", error);
  // 显示错误提示给用户
};
```

### 超时处理

- **客户端**: 如果90秒内未收到任何消息（包括ping），认为连接断开，触发重连。
- **服务器**: 如果90秒内未收到pong响应，主动关闭连接。

---

## 安全考虑

1. **会话验证**: 每个WebSocket连接必须携带有效的`session_id`，服务器验证会话是否存在。
2. **速率限制**: 单个会话每分钟最多10条用户消息，超出返回`error`消息并拒绝处理。
3. **输入验证**: 所有`user_message`的`content`字段长度限制在1-10000字符。
4. **CORS**: 生产环境需配置CORS白名单，防止未授权的跨域访问。

---

## 实现参考

### 后端（FastAPI）

```python
from fastapi import WebSocket, WebSocketDisconnect
import json
import asyncio

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await websocket.accept()
    
    try:
        # 心跳任务
        heartbeat_task = asyncio.create_task(send_heartbeat(websocket))
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message["type"] == "user_message":
                # 处理用户消息
                await handle_user_message(websocket, session_id, message["payload"])
            elif message["type"] == "pong":
                # 收到心跳响应
                pass
                
    except WebSocketDisconnect:
        heartbeat_task.cancel()
        print(f"会话{session_id}断开")
```

### 前端（Vue.js）

```javascript
// services/websocket.js
export class WebSocketClient {
  connect(sessionId) {
    this.ws = new WebSocket(`ws://localhost:8000/ws/${sessionId}`);
    
    this.ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      
      switch (message.type) {
        case 'assistant_message':
          this.handleAssistantMessage(message.payload);
          break;
        case 'tool_status':
          this.handleToolStatus(message.payload);
          break;
        case 'ping':
          this.ws.send(JSON.stringify({ type: 'pong' }));
          break;
        case 'error':
          this.handleError(message.payload);
          break;
      }
    };
  }
  
  sendMessage(content) {
    this.ws.send(JSON.stringify({
      type: 'user_message',
      payload: { content }
    }));
  }
}
```

---

## 下一步行动

- [x] Phase 1.3完成：WebSocket协议定义
- [ ] Phase 1.4待办：生成REST API契约（`contracts/api.yaml`）
- [ ] Phase 1.5待办：生成快速启动指南（`quickstart.md`）
