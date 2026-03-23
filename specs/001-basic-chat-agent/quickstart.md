# Quick Start Guide: 基础对话 Agent

**Feature**: 001-basic-chat-agent  
**Created**: 2026-03-23  
**Purpose**: 快速上手指南,5分钟内运行第一个对话 Agent

---

## 🎯 目标

通过本指南,你将:
- ✅ 完成开发环境配置
- ✅ 获取并配置 OpenAI API Key
- ✅ 运行你的第一个对话 Agent
- ✅ 理解基本的代码结构

**预计时间**: 5-10 分钟

---

## 📋 前置条件

在开始之前,请确保:

- [x] 已安装 **Python 3.9 或更高版本**
  ```bash
  python --version  # 应显示 Python 3.9.x 或更高
  ```

- [x] 已安装 **Git**(用于版本控制)
  ```bash
  git --version
  ```

- [x] 有基本的**命令行使用经验**

- [x] 有稳定的**网络连接**(访问 OpenAI API)

---

## 🚀 Step 1: 获取 OpenAI API Key

### 1.1 注册 OpenAI 账号

1. 访问 https://platform.openai.com/signup
2. 使用邮箱注册账号(或使用 Google/Microsoft 账号登录)
3. 验证邮箱地址

### 1.2 创建 API Key

1. 登录后访问 https://platform.openai.com/api-keys
2. 点击 **"Create new secret key"**
3. 命名为 `agent-learning-key`(可选)
4. **立即复制并保存** API Key(格式: `sk-xxxxxxxxxxxxxxxx`)
   - ⚠️ **重要**: API Key 只显示一次,请妥善保管

### 1.3 充值(可选但推荐)

- 学习本项目大约需要 $2-5 美元
- 访问 https://platform.openai.com/account/billing
- 充值最低 $5(推荐充值 $10-20 供长期学习使用)

---

## ⚙️ Step 2: 配置开发环境

### 2.1 创建虚拟环境

```bash
# 切换到项目目录
cd agent_my

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
venv\Scripts\activate

# 激活虚拟环境 (Linux/Mac)
source venv/bin/activate

# 确认虚拟环境已激活(命令行前缀应显示 (venv))
```

### 2.2 安装依赖

```bash
# 安装所有依赖包
pip install -r requirements.txt

# 验证安装
pip list | grep openai  # 应显示 openai 及版本号
```

**依赖清单**(已在 `requirements.txt` 中):
- `openai>=1.0.0` - OpenAI API 客户端
- `python-dotenv>=1.0.0` - 环境变量管理
- `pydantic>=2.5.0` - 数据验证
- `pytest>=8.0.0` - 测试框架
- `loguru>=0.7.0` - 日志库
- `rich>=13.7.0` - 终端美化

### 2.3 配置 API Key

```bash
# 复制环境变量模板
copy .env.example .env   # Windows
# 或
cp .env.example .env     # Linux/Mac

# 使用文本编辑器打开 .env 文件
notepad .env  # Windows
# 或
nano .env     # Linux/Mac
```

**编辑 `.env` 文件**:
```ini
# 将 your-openai-api-key-here 替换为你的真实 API Key
OPENAI_API_KEY=sk-your-real-api-key-here

# 其他配置保持默认即可
OPENAI_MODEL=gpt-3.5-turbo
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=2000
MAX_CONVERSATION_HISTORY=10
LOG_LEVEL=INFO
```

**保存文件**并关闭编辑器。

---

## 🎉 Step 3: 运行你的第一个 Agent

### 3.1 启动 Agent

```bash
# 确保虚拟环境已激活
# 运行主程序
python main.py
```

**预期输出**:
```
╭───────────────────── 🤖 AI Agent ──────────────────────╮
│                                                         │
│     欢迎使用 AI Agent!                                  │
│                                                         │
│     输入你的问题开始对话                                │
│     输入 'exit', 'quit' 或 '再见' 退出                  │
│                                                         │
╰─────────────────────────────────────────────────────────╯

You: _
```

### 3.2 开始对话

**示例对话**:
```
You: 你好,请介绍一下你自己

Agent: 你好!我是一个智能助手,专门帮助用户学习AI Agent开发知识。
我可以回答关于编程、算法、AI技术等方面的问题,用清晰易懂的语言
为你提供帮助。有什么我可以帮助你的吗?

You: 什么是AI Agent?

Agent: AI Agent(智能代理)是一个能够感知环境、做出决策并采取
行动的智能系统。简单来说,它是一个能够自主完成任务的AI程序...

You: exit

正在保存对话历史...
再见!对话已保存到 data/conversations/conversation_2026-03-23_143022_a1b2c3.json
```

### 3.3 查看对话历史

```bash
# 查看保存的对话文件
dir data\conversations\   # Windows
ls data/conversations/    # Linux/Mac

# 查看文件内容
type data\conversations\conversation_*.json  # Windows
cat data/conversations/conversation_*.json   # Linux/Mac
```

---

## 🧪 Step 4: 运行测试(可选)

### 4.1 运行所有测试

```bash
# 运行单元测试
pytest tests/unit/ -v

# 运行并查看覆盖率
pytest --cov=src --cov-report=html

# 打开覆盖率报告
htmlcov\index.html  # Windows 使用浏览器打开
```

### 4.2 预期结果

```
========== test session starts ==========
collected 15 items

tests/unit/test_config.py ✓✓✓           [ 20%]
tests/unit/test_message.py ✓✓✓          [ 40%]
tests/unit/test_conversation.py ✓✓✓✓    [ 66%]
tests/unit/test_llm_client.py ✓✓✓       [ 86%]
tests/unit/test_file_storage.py ✓✓      [100%]

========== 15 passed in 2.34s ==========

Coverage: 85%
```

---

## 📊 Step 5: 探索项目结构

```
agent_my/
├── src/                    # 源代码
│   ├── core/              # 核心模块(配置、消息)
│   ├── llm/               # LLM API 封装
│   ├── cli/               # 命令行界面
│   └── storage/           # 对话历史保存
├── tests/                  # 测试代码
├── data/                   # 数据目录(运行时生成)
│   └── conversations/     # 对话历史JSON文件
├── logs/                   # 日志文件(运行时生成)
├── main.py                 # 程序入口
├── .env                    # 你的配置文件
└── requirements.txt        # Python 依赖
```

**核心文件说明**:
- `main.py`: 程序启动入口
- `src/core/config.py`: 配置管理
- `src/core/message.py`: 消息数据模型
- `src/llm/client.py`: OpenAI API 客户端
- `src/cli/interface.py`: CLI 交互界面
- `src/storage/conversation.py`: 对话数据模型

---

## 🐛 常见问题排查

### 问题 1: API Key 无效

**错误信息**:
```
ValueError: API Key 无效或未设置,请检查 .env 文件中的 OPENAI_API_KEY
```

**解决方案**:
1. 检查 `.env` 文件中的 API Key 格式是否正确(应以 `sk-` 开头)
2. 确认 API Key 已复制完整(无多余空格)
3. 访问 https://platform.openai.com/api-keys 验证 Key 是否有效

---

### 问题 2: 网络连接失败

**错误信息**:
```
APIConnectionError: 无法连接到 OpenAI API,请检查网络连接
```

**解决方案**:
1. 检查网络连接是否正常
2. 如果在中国大陆,可能需要配置代理:
   ```bash
   # 在 .env 文件中添加
   HTTP_PROXY=http://your-proxy:port
   HTTPS_PROXY=http://your-proxy:port
   ```
3. 或使用支持 OpenAI API 的第三方服务

---

### 问题 3: 依赖安装失败

**错误信息**:
```
ERROR: Could not find a version that satisfies the requirement...
```

**解决方案**:
```bash
# 升级 pip
python -m pip install --upgrade pip

# 清理缓存后重新安装
pip cache purge
pip install -r requirements.txt
```

---

### 问题 4: Python 版本过低

**错误信息**:
```
SyntaxError: invalid syntax (使用了 Python 3.9+ 特性)
```

**解决方案**:
1. 升级 Python 到 3.9 或更高版本
2. 访问 https://www.python.org/downloads/ 下载最新版本
3. 重新创建虚拟环境

---

## 🎓 下一步学习

恭喜!你已经成功运行了第一个对话 Agent。接下来你可以:

### 1. **理解代码**
- 阅读 `src/core/message.py`,理解消息数据模型
- 阅读 `src/llm/client.py`,理解 OpenAI API 调用
- 阅读 `research.md`,了解技术选型理由

### 2. **实践 TDD**
- 运行 `/speckit.tasks` 生成任务列表
- 按照 TDD 流程实现功能:
  1. 写测试
  2. 运行测试(失败 - Red)
  3. 写代码
  4. 运行测试(通过 - Green)
  5. 重构(Refactor)

### 3. **扩展功能**
- 实现 P2: 上下文记忆(滑动窗口)
- 实现 P3: 对话历史保存
- 添加更多测试用例

### 4. **阅读文档**
- [规范文档](spec.md) - 功能需求
- [实现计划](plan.md) - 技术方案
- [研究文档](research.md) - 技术深入
- [数据模型](data-model.md) - 数据结构

---

## 💡 学习提示

### ✅ DO (推荐做法)
- ✅ 每天编码 30-60 分钟,保持连续性
- ✅ 详细阅读代码注释,理解每行代码的作用
- ✅ 遇到问题先看日志文件 `logs/agent_*.log`
- ✅ 记录学习笔记到 `docs/learning-notes/001-basic-chat-agent.md`
- ✅ 每完成一个任务就运行测试并提交代码

### ❌ DON'T (避免的做法)
- ❌ 不要跳过测试编写环节
- ❌ 不要复制粘贴代码而不理解
- ❌ 不要硬编码 API Key 到代码中
- ❌ 不要一次性实现所有功能(遵循渐进式原则)
- ❌ 不要忽略错误提示和警告

---

## 📞 获取帮助

如果遇到问题:
1. **查看日志**: `logs/agent_*.log` 文件
2. **查看文档**: `docs/` 目录下的相关文档
3. **查看测试**: `tests/` 目录下的测试用例
4. **参考规范**: `.specify/memory/constitution.md` 项目宪章

---

## ✅ 完成检查清单

- [ ] 成功运行 `python main.py`
- [ ] 完成至少一次完整对话
- [ ] 在 `data/conversations/` 目录找到保存的 JSON 文件
- [ ] 运行测试并看到通过结果
- [ ] 理解项目目录结构
- [ ] 阅读至少一个源代码文件
- [ ] 开始记录学习笔记

**全部完成?** 🎉 你已经成功入门!

---

**接下来**: 运行 `/speckit.tasks` 生成详细的任务列表,开始 TDD 开发!
