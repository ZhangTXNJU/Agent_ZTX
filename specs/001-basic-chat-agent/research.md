# Research & Technology Decisions: 基础对话 Agent

**Feature**: 001-basic-chat-agent  
**Created**: 2026-03-23  
**Purpose**: 记录技术选型、最佳实践研究和设计决策

---

## 1. OpenAI SDK 使用最佳实践

### 研究任务
如何正确使用 OpenAI Python SDK 进行对话式 Agent 开发?

### 决策: 使用 OpenAI SDK v1.0+ 的新 API

**选择理由**:
- ✅ 官方维护,API 稳定且持续更新
- ✅ 支持最新的 GPT-3.5-turbo 和 GPT-4 模型
- ✅ 提供同步和异步两种调用方式
- ✅ 内置重试机制和错误处理
- ✅ 类型提示完善,IDE 支持好

**核心 API 使用**:
```python
from openai import OpenAI

# 初始化客户端(推荐从环境变量读取)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 调用对话 API
response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": "你是一个智能助手"},
        {"role": "user", "content": "你好"}
    ],
    temperature=0.7,
    max_tokens=2000
)

# 获取回复
reply = response.choices[0].message.content
```

**最佳实践**:
1. **环境变量管理 API Key**: 使用 `python-dotenv` 从 `.env` 文件读取,避免硬编码
2. **模型选择**: 学习阶段使用 `gpt-3.5-turbo`(性价比高,速度快)
3. **温度参数**: 默认 0.7,平衡创造性和一致性
4. **Max Tokens**: 设置合理上限(如 2000),避免超额费用

**参考资料**:
- OpenAI Python SDK 文档: https://github.com/openai/openai-python
- OpenAI API 参考: https://platform.openai.com/docs/api-reference
- Chat Completions Guide: https://platform.openai.com/docs/guides/chat

---

## 2. 上下文记忆管理策略

### 研究任务
如何实现会话内上下文记忆(保留最近 10 轮对话)?

### 决策: 滑动窗口 + 消息列表

**方案**: 使用 Python 列表存储消息,达到上限后删除最早的消息。

**数据结构**:
```python
from collections import deque

class ContextMemory:
    """上下文记忆管理器"""
    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns  # 最大轮数
        # 使用 deque 实现高效的滑动窗口
        # maxlen 自动维护最大长度,新增时自动删除最早的
        self.messages = deque(maxlen=max_turns * 2)  # *2 因为每轮有 user + assistant
        
    def add_message(self, role: str, content: str):
        """添加消息到上下文"""
        self.messages.append({"role": role, "content": content})
        
    def get_messages(self) -> list:
        """获取当前上下文消息列表"""
        return list(self.messages)
```

**为何选择这个方案**:
- ✅ **简单直观**: 初学者容易理解滑动窗口概念
- ✅ **内存高效**: `deque` 的 `maxlen` 自动管理大小
- ✅ **性能优秀**: O(1) 时间复杂度的追加和删除
- ✅ **符合需求**: 满足保留最近 10 轮的要求

**替代方案对比**:

| 方案 | 优点 | 缺点 | 为何未选择 |
|------|------|------|-----------|
| 固定数组 + 索引 | 内存占用固定 | 实现复杂,需手动管理索引 | 对学习者不友好 |
| 完整历史 + 截断 | 实现简单 | 内存无限增长,需手动截断 | 不够优雅,容易忘记截断 |
| LangChain Memory | 功能丰富 | 引入额外依赖,过于复杂 | 第一个功能应手写理解原理 |

**学习要点**:
1. 理解滑动窗口算法的原理
2. 掌握 `collections.deque` 的使用
3. 理解为何每轮对话产生 2 条消息(user + assistant)

**注意事项**:
- System message 不计入轮数,始终保留在消息列表开头
- Token 计数需要考虑所有消息累积的 Token 数
- 超过模型上限(如 4096)时需要额外截断

---

## 3. 错误处理和重试机制

### 研究任务
如何优雅处理 OpenAI API 调用失败(网络错误、API 错误、配额错误)?

### 决策: 自定义异常 + 指数退避重试

**错误分类**:
```python
# src/llm/exceptions.py

class LLMError(Exception):
    """LLM 相关错误的基类"""
    pass

class APIConnectionError(LLMError):
    """网络连接错误"""
    message = "无法连接到 OpenAI API,请检查网络连接"

class AuthenticationError(LLMError):
    """API Key 无效"""
    message = "API Key 无效或未设置,请检查 .env 文件中的 OPENAI_API_KEY"

class RateLimitError(LLMError):
    """请求频率限制"""
    message = "API 调用频率超限,请稍后再试"

class QuotaExceededError(LLMError):
    """配额耗尽"""
    message = "API 配额已用完,请充值或检查使用情况"

class ModelError(LLMError):
    """模型相关错误"""
    pass
```

**重试策略**:
```python
import time
from openai import OpenAI, APIError

def call_openai_with_retry(
    client: OpenAI,
    messages: list,
    max_retries: int = 3
) -> str:
    """
    调用 OpenAI API,支持重试
    
    Args:
        client: OpenAI 客户端
        messages: 消息列表
        max_retries: 最大重试次数
        
    Returns:
        AI 回复内容
        
    Raises:
        LLMError: API 调用失败
    """
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.7,
                max_tokens=2000
            )
            return response.choices[0].message.content
            
        except APIError as e:
            # 可重试的错误(网络、服务器临时问题)
            if attempt < max_retries - 1:
                # 指数退避: 1秒, 2秒, 4秒
                wait_time = 2 ** attempt
                print(f"API 调用失败,{wait_time}秒后重试...")
                time.sleep(wait_time)
                continue
            else:
                raise APIConnectionError() from e
                
        except Exception as e:
            # 不可重试的错误(认证、配额)
            if "authentication" in str(e).lower():
                raise AuthenticationError() from e
            elif "rate_limit" in str(e).lower():
                raise RateLimitError() from e
            elif "quota" in str(e).lower():
                raise QuotaExceededError() from e
            else:
                raise LLMError(f"未知错误: {e}") from e
```

**为何选择这个方案**:
- ✅ **用户友好**: 每种错误都有清晰的中文提示
- ✅ **智能重试**: 只对临时错误重试,永久错误立即返回
- ✅ **指数退避**: 避免重试风暴,符合最佳实践
- ✅ **学习价值**: 展示异常处理和重试模式

**学习要点**:
1. 自定义异常类的继承体系设计
2. 指数退避算法(Exponential Backoff)
3. 区分可重试和不可重试错误
4. 使用 `from e` 保留原始异常堆栈

---

## 4. 日志记录方案

### 研究任务
如何实现结构化日志,便于调试和学习?

### 决策: Loguru 日志库

**选择理由**:
- ✅ **开箱即用**: 无需复杂配置
- ✅ **格式美观**: 自动彩色输出,易于阅读
- ✅ **功能丰富**: 支持文件轮转、异常追踪
- ✅ **性能优秀**: 异步写入,不阻塞主线程

**配置示例**:
```python
from loguru import logger
import sys

# 配置日志
logger.remove()  # 移除默认处理器

# 添加控制台输出(开发时使用)
logger.add(
    sys.stderr,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO"
)

# 添加文件输出
logger.add(
    "logs/agent_{time:YYYY-MM-DD}.log",
    rotation="1 day",      # 每天轮转
    retention="7 days",    # 保留 7 天
    compression="zip",     # 压缩旧日志
    encoding="utf-8",
    level="DEBUG"
)

# 使用示例
logger.info("Agent 启动")
logger.debug(f"API 调用,消息数: {len(messages)}")
logger.error("API 调用失败", exc_info=True)
```

**日志级别使用规范**:
- `DEBUG`: 详细的调试信息(API 请求内容、Token 数)
- `INFO`: 关键操作(启动、退出、保存历史)
- `WARNING`: 警告信息(接近 Token 限制、重试)
- `ERROR`: 错误信息(API 失败、文件写入失败)
- `CRITICAL`: 严重错误(无法恢复的错误)

**替代方案对比**:

| 方案 | 优点 | 缺点 | 为何未选择 |
|------|------|------|-----------|
| Python logging | 标准库,无需安装 | 配置繁琐,格式单调 | 对初学者不友好 |
| print() | 最简单 | 无法控制级别,难以管理 | 不符合工程实践 |
| structlog | 结构化日志,JSON 输出 | 配置复杂,学习曲线陡 | 过于专业,不适合学习项目 |

---

## 5. 测试策略设计

### 研究任务
如何实现 TDD,覆盖单元测试、集成测试和端到端测试?

### 决策: Pytest + Mock + 测试夹具(Fixture)

**三层测试架构**:

```
tests/
├── unit/              # 单元测试(隔离测试单个函数/类)
│   ├── test_config.py          # 配置管理
│   ├── test_message.py         # 消息模型
│   ├── test_llm_client.py      # LLM 客户端(Mock API)
│   ├── test_conversation.py    # 对话模型
│   └── test_file_storage.py    # 文件存储
│
├── integration/       # 集成测试(测试模块间交互)
│   ├── test_agent_llm.py       # Agent 与 LLM 集成(真实 API 或录制)
│   └── test_full_flow.py       # 完整对话流程
│
└── e2e/              # 端到端测试(模拟用户交互)
    └── test_cli_interaction.py # CLI 完整交互场景
```

**单元测试示例**(使用 Mock):
```python
# tests/unit/test_llm_client.py
import pytest
from unittest.mock import Mock, patch
from src.llm.client import OpenAIClient

def test_send_message_success():
    """测试 API 调用成功情况"""
    # Given: Mock OpenAI API 返回成功响应
    with patch('openai.OpenAI') as mock_openai:
        mock_client = Mock()
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content="你好!"))]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        # When: 发送消息
        client = OpenAIClient(api_key="test-key")
        response = client.send_message([{"role": "user", "content": "你好"}])
        
        # Then: 返回正确内容
        assert response == "你好!"
        mock_client.chat.completions.create.assert_called_once()

def test_send_message_api_error():
    """测试 API 调用失败情况"""
    # Given: Mock API 抛出异常
    with patch('openai.OpenAI') as mock_openai:
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = Exception("Network error")
        mock_openai.return_value = mock_client
        
        # When/Then: 应该抛出自定义异常
        client = OpenAIClient(api_key="test-key")
        with pytest.raises(APIConnectionError):
            client.send_message([{"role": "user", "content": "你好"}])
```

**集成测试示例**(可选真实 API):
```python
# tests/integration/test_agent_llm.py
import pytest
import os

@pytest.mark.integration
@pytest.mark.skipif(not os.getenv("OPENAI_API_KEY"), reason="需要真实 API Key")
def test_real_conversation_flow():
    """测试真实对话流程(需要 API Key)"""
    # Given: 创建 Agent
    agent = BasicChatAgent()
    
    # When: 进行两轮对话
    response1 = agent.chat("我叫张三")
    response2 = agent.chat("我叫什么名字?")
    
    # Then: 第二轮应该记得上下文
    assert "张三" in response2
```

**测试工具选择**:
- **pytest**: 主测试框架,简洁易用
- **pytest-cov**: 代码覆盖率报告
- **pytest-mock**: Mock 对象支持
- **pytest-asyncio**: 异步测试支持(如需要)

**测试命令**:
```bash
# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit/

# 运行集成测试(跳过需要 API 的测试)
pytest tests/integration/ -m "not integration"

# 生成覆盖率报告
pytest --cov=src --cov-report=html
```

**学习要点**:
1. TDD 流程: Red(写测试,失败) → Green(写代码,通过) → Refactor(重构)
2. Mock 的使用: 隔离外部依赖(API、文件系统)
3. Fixture 的使用: 测试数据和对象的复用
4. 测试命名规范: `test_<function>_<scenario>`

---

## 6. 配置管理方案

### 研究任务
如何管理 API Key、模型参数等配置?

### 决策: Pydantic + python-dotenv

**方案**: 使用 Pydantic 进行类型安全的配置管理。

```python
# src/core/config.py
from pydantic import BaseModel, Field, validator
from pydantic_settings import BaseSettings
from typing import Optional
import os

class AgentConfig(BaseSettings):
    """Agent 配置类"""
    
    # OpenAI 配置
    openai_api_key: str = Field(..., description="OpenAI API Key")
    openai_model: str = Field(default="gpt-3.5-turbo", description="使用的模型")
    openai_temperature: float = Field(default=0.7, ge=0, le=2, description="温度参数")
    openai_max_tokens: int = Field(default=2000, gt=0, description="最大 Token 数")
    
    # Agent 配置
    max_context_turns: int = Field(default=10, gt=0, description="上下文窗口大小(轮数)")
    conversation_dir: str = Field(default="data/conversations", description="对话历史目录")
    
    # 日志配置
    log_level: str = Field(default="INFO", description="日志级别")
    log_dir: str = Field(default="logs", description="日志目录")
    
    @validator("openai_api_key")
    def validate_api_key(cls, v):
        """验证 API Key 格式"""
        if not v or v == "your-api-key-here":
            raise ValueError("请在 .env 文件中设置有效的 OPENAI_API_KEY")
        if not v.startswith("sk-"):
            raise ValueError("OpenAI API Key 应该以 'sk-' 开头")
        return v
    
    class Config:
        env_file = ".env"  # 从 .env 文件读取
        env_file_encoding = "utf-8"
        case_sensitive = False  # 环境变量不区分大小写

# 使用示例
config = AgentConfig()
print(f"使用模型: {config.openai_model}")
```

**为何选择 Pydantic**:
- ✅ **类型安全**: 自动验证类型和取值范围
- ✅ **IDE 支持**: 完整的类型提示和自动补全
- ✅ **自动转换**: 环境变量自动转换为正确类型
- ✅ **验证器**: 自定义验证逻辑(如 API Key 格式检查)
- ✅ **文档生成**: 字段描述可用于生成文档

---

## 7. 数据持久化方案

### 研究任务
如何保存对话历史到本地文件?

### 决策: JSON 格式 + 时间戳文件名

**文件命名规则**:
```
data/conversations/conversation_2026-03-23_143022_abc123.json
                   └────────────┬──────────────┘ └──┬──┘
                           时间戳(精确到秒)        UUID前6位
```

**JSON 结构**:
```json
{
  "conversation_id": "abc123-def456-ghi789",
  "created_at": "2026-03-23T14:30:22+08:00",
  "ended_at": "2026-03-23T14:35:10+08:00",
  "model": "gpt-3.5-turbo",
  "total_turns": 5,
  "messages": [
    {
      "role": "system",
      "content": "你是一个智能助手",
      "timestamp": null
    },
    {
      "role": "user",
      "content": "你好",
      "timestamp": "2026-03-23T14:30:22+08:00"
    },
    {
      "role": "assistant",
      "content": "你好!有什么我可以帮助你的吗?",
      "timestamp": "2026-03-23T14:30:24+08:00"
    }
  ],
  "metadata": {
    "total_tokens": 150,
    "estimated_cost": 0.0003
  }
}
```

**实现要点**:
1. 使用 `uuid` 生成唯一会话 ID
2. 使用 `datetime` 生成 ISO 8601 格式时间戳
3. 使用 `json.dumps(ensure_ascii=False, indent=2)` 保证中文可读
4. 保存前创建目录(如不存在)
5. 异常处理:磁盘已满、权限不足等

**为何选择 JSON**:
- ✅ 人类可读,方便检查和调试
- ✅ Python 原生支持,无需额外依赖
- ✅ 可直接加载为 Python 字典
- ✅ 跨平台兼容性好

**替代方案**: Markdown 格式(更适合阅读,但不便于程序化处理)

---

## 8. CLI 交互设计

### 研究任务
如何实现友好的命令行交互界面?

### 决策: Rich 库 + input() 循环

**选择 Rich 库的理由**:
- ✅ 彩色输出,区分用户和 Agent 消息
- ✅ 支持 Markdown 渲染
- ✅ 进度条和 Spinner(显示 API 调用中)
- ✅ 表格、面板等丰富组件

**交互流程设计**:
```python
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

console = Console()

def run_chat_loop():
    """主对话循环"""
    # 显示欢迎消息
    console.print(Panel(
        "[bold cyan]欢迎使用 AI Agent![/bold cyan]\n\n"
        "输入你的问题开始对话\n"
        "输入 'exit', 'quit' 或 '再见' 退出",
        title="🤖 AI Agent",
        border_style="cyan"
    ))
    
    while True:
        # 获取用户输入
        console.print("\n[bold green]You:[/bold green]", end=" ")
        user_input = input().strip()
        
        # 检查退出命令
        if user_input.lower() in ['exit', 'quit', '再见']:
            console.print("[yellow]正在保存对话历史...[/yellow]")
            # 保存逻辑
            console.print("[green]再见!对话已保存。[/green]")
            break
        
        # 验证输入
        if not user_input:
            console.print("[red]请输入有效的问题[/red]")
            continue
        
        # 显示加载动画
        with console.status("[yellow]Agent 正在思考...[/yellow]"):
            response = agent.chat(user_input)
        
        # 显示 Agent 回复(支持 Markdown)
        console.print("\n[bold blue]Agent:[/bold blue]")
        console.print(Markdown(response))
```

**学习要点**:
1. 循环结构和退出条件
2. 输入验证和错误提示
3. 用户体验设计(颜色、图标、动画)

---

## 总结

### 技术栈最终选择

| 层级 | 技术选择 | 理由 |
|------|---------|------|
| LLM | OpenAI SDK + GPT-3.5-turbo | 官方支持,性价比高 |
| 配置管理 | Pydantic + python-dotenv | 类型安全,易于验证 |
| 日志 | Loguru | 开箱即用,格式美观 |
| CLI | Rich | 用户体验好 |
| 数据存储 | JSON | 简单直观,易于调试 |
| 测试 | Pytest + Mock | 行业标准,功能完善 |
| 内存管理 | collections.deque | 高效的滑动窗口 |

### 学习路径建议

1. **第1周**: 实现 P1(基础对话)
   - 掌握 OpenAI API 调用
   - 理解消息格式
   - 实现基础错误处理

2. **第2周**: 实现 P2(上下文记忆)
   - 理解滑动窗口算法
   - 实现消息队列管理
   - 完善单元测试

3. **第3周**: 实现 P3(历史保存)
   - 文件 I/O 操作
   - JSON 序列化
   - 集成测试和 E2E 测试

### 下一步

- ✅ 研究完成
- ⏭️ 进入 Phase 1: 生成 `data-model.md`
- ⏭️ 进入 Phase 1: 生成 `quickstart.md`
