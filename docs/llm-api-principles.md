# 大模型 API 原理详解

## 📖 目录

1. [什么是大模型 API](#什么是大模型-api)
2. [API 调用流程](#api-调用流程)
3. [核心概念详解](#核心概念详解)
4. [HTTP 请求剖析](#http-请求剖析)
5. [OpenAI 兼容协议](#openai-兼容协议)
6. [为什么可以替换](#为什么可以替换)

---

## 🤖 什么是大模型 API

### 本质

**大模型 API 就是一个 HTTP 接口**,让你通过网络调用远程的大语言模型。

```
你的程序 --HTTP请求--> API服务器 --> 大模型推理 --> 返回结果 --> 你的程序
```

### 类比理解

就像**调用外卖 API**:
- 你(客户端)发送请求: "我要一份炒饭"
- 外卖平台(API 服务器)接收请求
- 餐厅(大模型)制作菜品
- 外卖员(网络)送餐
- 你收到炒饭(模型回复)

---

## 🔄 API 调用流程

### 完整流程图

```
┌──────────────┐
│   你的程序    │
│  (Python)    │
└──────┬───────┘
       │ 1. 构造请求
       ▼
┌──────────────────────────────┐
│  HTTP POST 请求               │
│  URL: https://api.xxx.com/... │
│  Headers: {                   │
│    "Authorization": "sk-..." │
│  }                            │
│  Body: {                      │
│    "model": "deepseek-chat", │
│    "messages": [...]          │
│  }                            │
└──────┬───────────────────────┘
       │ 2. 发送到网络
       ▼
┌──────────────┐
│   互联网      │
└──────┬───────┘
       │ 3. 到达 API 服务器
       ▼
┌──────────────────┐
│  API 服务器       │
│  - 验证 API Key  │
│  - 检查余额      │
│  - 参数验证      │
└──────┬───────────┘
       │ 4. 转发给模型
       ▼
┌──────────────────┐
│   大语言模型      │
│  - Token化       │
│  - 推理计算      │
│  - 生成回复      │
└──────┬───────────┘
       │ 5. 返回结果
       ▼
┌──────────────────┐
│  HTTP 响应        │
│  Status: 200      │
│  Body: {          │
│    "choices": [   │
│      {            │
│        "message": │
│          "你好!"  │
│      }            │
│    ]              │
│  }                │
└──────┬───────────┘
       │ 6. 返回给程序
       ▼
┌──────────────┐
│   你的程序    │
│  解析并显示   │
└──────────────┘
```

### 代码层面的流程

```python
# 1. 创建客户端
from openai import OpenAI
client = OpenAI(
    api_key="sk-xxx",
    base_url="https://api.deepseek.com"  # 关键!切换服务商
)

# 2. 构造消息
messages = [
    {"role": "system", "content": "你是助手"},
    {"role": "user", "content": "你好"}
]

# 3. 发送请求(HTTP POST)
response = client.chat.completions.create(
    model="deepseek-chat",
    messages=messages,
    temperature=0.7
)

# 4. 解析响应
reply = response.choices[0].message.content
print(reply)  # 输出: "你好!很高兴见到你"
```

---

## 📚 核心概念详解

### 1. API Key (API 密钥)

**是什么**: 就像你的**身份证**,证明你有权限使用这个 API。

**格式**: `sk-` 开头的长字符串
```
sk-1234567890abcdefghijklmnopqrst
```

**作用**:
- 认证身份: 证明你是谁
- 计费依据: 根据你的 Key 扣费
- 权限控制: 控制你能用哪些模型

**安全性**:
- ⚠️ 绝对不要公开(相当于银行卡密码)
- ✅ 使用 `.env` 文件存储
- ✅ 添加到 `.gitignore`,不要提交到 Git

---

### 2. Base URL (API 基础地址)

**是什么**: API 服务器的**地址**,告诉请求发送到哪里。

**类比**: 就像外卖地址
- OpenAI: "北京市朝阳区 xx 路 xx 号"
- DeepSeek: "上海市浦东区 yy 路 yy 号"

**常见 Base URL**:
```python
# OpenAI 官方
"https://api.openai.com/v1"

# DeepSeek
"https://api.deepseek.com"

# 硅基流动
"https://api.siliconflow.cn/v1"

# 智谱 AI
"https://open.bigmodel.cn/api/paas/v4/"
```

**为什么可以切换?**
因为这些服务都遵循 OpenAI 的 API 规范(兼容协议),只是服务器地址不同!

---

### 3. Model (模型名称)

**是什么**: 选择使用哪个**具体的模型**。

**类比**: 点外卖时选择哪个餐厅
- "gpt-3.5-turbo" = 选择麦当劳
- "gpt-4" = 选择米其林餐厅
- "deepseek-chat" = 选择本地特色餐厅

**常见模型**:

| 服务商 | 模型名称 | 特点 |
|--------|---------|------|
| OpenAI | gpt-3.5-turbo | 快速,便宜 |
| OpenAI | gpt-4 | 强大,昂贵 |
| DeepSeek | deepseek-chat | 对话专用,极便宜 |
| DeepSeek | deepseek-coder | 代码专用 |
| 通义千问 | qwen-max | 阿里云,中文强 |
| 智谱 AI | glm-4 | 清华出品 |

---

### 4. Messages (消息列表)

**是什么**: 对话历史,包含你和 AI 的所有对话。

**格式**:
```python
messages = [
    {
        "role": "system",   # 角色: 系统
        "content": "你是助手"  # 内容: 定义行为
    },
    {
        "role": "user",     # 角色: 用户
        "content": "你好"    # 内容: 用户输入
    },
    {
        "role": "assistant",  # 角色: AI 助手
        "content": "你好!"   # 内容: AI 回复
    },
    {
        "role": "user",
        "content": "今天天气如何?"  # 新的问题
    }
]
```

**三种角色**:
1. **system**: 系统提示(定义 AI 行为)
   - 例如: "你是一个Python专家"
   - 只需要一条,放在最开始

2. **user**: 用户消息(你的输入)
   - 例如: "帮我写一个排序算法"

3. **assistant**: AI 回复
   - 例如: "好的,这里是冒泡排序..."

**为什么需要历史?**
→ 让 AI 知道上下文,实现连贯对话!

---

### 5. Temperature (温度)

**是什么**: 控制 AI 回复的**随机性**。

**工作原理**:
模型生成文本时,每次选择下一个词都有多个候选:
```
问题: "今天天气如何?"

Temperature = 0.0 (确定性)
→ 总是选概率最高的词
→ 回复: "今天天气晴朗,温度适宜。"
→ 每次回复几乎一样

Temperature = 1.0 (随机性)
→ 根据概率分布随机选择
→ 回复可能是:
  - "今天阳光明媚,适合出游!"
  - "天气不错,建议带把伞以防万一。"
  - "嗯,挺好的,就是有点热。"
→ 每次回复不同
```

**参数范围**: 0.0 - 2.0
- **0.0 - 0.3**: 最保守,适合需要准确答案的场景
  - 使用场景: 知识问答、代码生成、数学计算
  
- **0.4 - 0.7**: 平衡(默认 0.7)
  - 使用场景: 日常对话、通用助手

- **0.8 - 1.5**: 创造性
  - 使用场景: 创意写作、头脑风暴

- **1.5 - 2.0**: 最随机
  - 使用场景: 艺术创作、随机生成

---

### 6. Max Tokens (最大 Token 数)

**是什么**: 限制 AI 回复的**最大长度**。

**Token 是什么?**
Token 是文本的**最小单位**,可以理解为"词块":
```
英文: 1 word ≈ 1-2 tokens
  "Hello world" = 2 tokens

中文: 1 字 ≈ 1-2 tokens
  "你好世界" = 4-8 tokens (取决于分词方式)

平均: 1 token ≈ 0.75 英文单词 ≈ 1.5 中文字
```

**示例**:
```python
max_tokens=100   # 约 75 英文单词或 150 中文字
max_tokens=500   # 约 375 英文单词或 750 中文字
max_tokens=2000  # 约 1500 英文单词或 3000 中文字
```

**为什么限制?**
1. **成本控制**: Token 越多,费用越高
2. **速度考虑**: Token 越多,生成越慢
3. **需求匹配**: 简短问答不需要长回复

---

## 🌐 HTTP 请求剖析

### 实际发送的 HTTP 请求

当你调用 API 时,实际上发送的是这样的 HTTP 请求:

```http
POST /v1/chat/completions HTTP/1.1
Host: api.deepseek.com
Content-Type: application/json
Authorization: Bearer sk-your-api-key-here

{
  "model": "deepseek-chat",
  "messages": [
    {
      "role": "system",
      "content": "你是一个智能助手"
    },
    {
      "role": "user",
      "content": "你好"
    }
  ],
  "temperature": 0.7,
  "max_tokens": 2000
}
```

### API 返回的响应

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": "chatcmpl-123456",
  "object": "chat.completion",
  "created": 1677652288,
  "model": "deepseek-chat",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "你好!很高兴见到你。有什么我可以帮助你的吗?"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 20,     # 输入 Token 数
    "completion_tokens": 15, # 输出 Token 数
    "total_tokens": 35       # 总 Token 数
  }
}
```

### 你的程序如何处理

```python
# OpenAI SDK 帮你封装了 HTTP 请求
response = client.chat.completions.create(...)

# 实际上 SDK 内部做了:
# 1. 构造 JSON 请求体
# 2. 添加 Authorization header
# 3. 发送 POST 请求到 base_url/v1/chat/completions
# 4. 接收响应
# 5. 解析 JSON
# 6. 返回 Python 对象

# 你只需要:
reply = response.choices[0].message.content
```

---

## 🔌 OpenAI 兼容协议

### 什么是兼容协议?

**OpenAI 定义了一套 API 规范**,其他服务商可以遵循这套规范,让用户无缝切换。

就像**充电接口标准**:
- USB-C 是标准接口
- 无论苹果、华为、小米的充电器
- 只要是 USB-C 接口,都能互相使用

**OpenAI API 就是"大模型领域的 USB-C"**

### 兼容协议的核心

只要服务商实现了相同的:
1. **请求格式**: POST /v1/chat/completions
2. **请求参数**: model, messages, temperature, max_tokens
3. **响应格式**: choices[0].message.content
4. **认证方式**: Authorization: Bearer sk-xxx

你的代码就可以**零修改**切换!

### 示例对比

**OpenAI**:
```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-openai-key",
    base_url="https://api.openai.com/v1"
)

response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Hello"}]
)
```

**DeepSeek** (只改 2 行!):
```python
from openai import OpenAI  # 注意:仍然用 OpenAI SDK!

client = OpenAI(
    api_key="sk-deepseek-key",      # 改这里
    base_url="https://api.deepseek.com"  # 改这里
)

response = client.chat.completions.create(
    model="deepseek-chat",  # 改模型名
    messages=[{"role": "user", "content": "Hello"}]
)
# 其他代码完全一样!
```

---

## 💡 为什么可以替换?

### 1. 协议兼容

就像**手机 SIM 卡**:
- 中国移动的手机可以用联通卡
- 因为都遵循 GSM/CDMA 标准

大模型 API:
- OpenAI 定义了标准
- DeepSeek/通义千问遵循标准
- 所以可以互换

### 2. 请求响应一致

**请求格式相同**:
```json
{
  "model": "xxx",
  "messages": [...],
  "temperature": 0.7
}
```

**响应格式相同**:
```json
{
  "choices": [
    {
      "message": {
        "content": "AI 回复"
      }
    }
  ]
}
```

### 3. SDK 抽象层

OpenAI SDK 不关心你用的是谁的服务,只关心:
- 请求能发出去(`base_url`)
- 响应能解析(JSON 格式兼容)

```python
# OpenAI SDK 的工作原理
class OpenAI:
    def __init__(self, api_key, base_url):
        self.api_key = api_key
        self.base_url = base_url  # 关键!可配置的地址
    
    def chat_completions_create(self, model, messages, ...):
        # 1. 构造请求
        url = f"{self.base_url}/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        body = {"model": model, "messages": messages, ...}
        
        # 2. 发送请求
        response = requests.post(url, headers=headers, json=body)
        
        # 3. 解析响应
        return response.json()
```

**关键点**: `base_url` 可以指向任何兼容的服务!

---

## 🎯 实际应用

### 你的项目如何做到可替换

**配置文件** (`.env`):
```ini
# 方案 A: DeepSeek
OPENAI_API_KEY=sk-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_MODEL=deepseek-chat

# 方案 B: 只需改这 3 行,其他代码不变!
# OPENAI_API_KEY=sk-openai-key
# OPENAI_BASE_URL=https://api.openai.com/v1
# OPENAI_MODEL=gpt-3.5-turbo
```

**核心代码** (`src/llm/client.py`):
```python
class LLMClient:
    def __init__(self, api_key, base_url, model):
        # 关键:base_url 可配置
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url  # 传入配置的 URL
        )
        self.model = model
    
    def chat(self, messages):
        # 调用方式完全一样
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages
        )
        return response.choices[0].message.content
```

### 成本对比

| 对话次数 | OpenAI (GPT-3.5) | DeepSeek | 节省 |
|---------|-----------------|----------|------|
| 100 次 | ¥10 | ¥0.10 | 99% |
| 1000 次 | ¥100 | ¥1 | 99% |
| 10000 次 | ¥1000 | ¥10 | 99% |

**结论**: 完全可以用 DeepSeek 学习,几乎不花钱!

---

## 📖 总结

### 核心原理
1. **大模型 API = HTTP 接口**
2. **OpenAI 定义了标准协议**
3. **其他服务商兼容这个协议**
4. **通过 base_url 切换服务商**

### 关键参数
- `api_key`: 身份认证
- `base_url`: 服务器地址(可替换)
- `model`: 模型选择
- `messages`: 对话历史
- `temperature`: 随机性(0-2)
- `max_tokens`: 长度限制

### 为什么选 DeepSeek
1. ✅ 100% 兼容 OpenAI
2. ✅ 价格便宜 99%
3. ✅ 性能优秀
4. ✅ 国内直接访问
5. ✅ 适合学习和开发

**下一步**: 按照 `docs/deepseek-setup-guide.md` 配置你的 API Key,开始使用! 🚀
