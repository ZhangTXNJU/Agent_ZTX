# AI Agent 学习项目

> 从零开始构建 AI Agent,系统掌握 Agent 应用开发技能

## 📚 项目简介

这是一个面向学习的 AI Agent 开发项目,目标是通过渐进式的实践掌握以下核心能力:

- **LLM 集成**: 理解和使用大语言模型 API
- **Prompt 工程**: 设计高效的提示词和对话流程
- **工具调用**: 实现 Function Calling 和外部工具集成
- **记忆系统**: 构建上下文管理和长期记忆
- **多 Agent 协作**: 设计和实现 Agent 之间的协同工作

## 🎯 学习路线

本项目采用渐进式学习路径,每个阶段都是独立可运行的:

### 阶段 1: Hello World Agent (基础)
- **目标**: 完成第一个 LLM 调用,理解基本流程
- **技能**: API 调用、环境配置、错误处理
- **产出**: 可以对话的简单 Agent

### 阶段 2: Prompt 工程 Agent (进阶)
- **目标**: 掌握提示词设计技巧
- **技能**: System Prompt、Few-shot Learning、Chain-of-Thought
- **产出**: 具有特定角色和能力的 Agent

### 阶段 3: 工具调用 Agent (核心)
- **目标**: 实现 Function Calling
- **技能**: 工具定义、参数解析、结果返回
- **产出**: 可以查询天气、搜索网页的 Agent

### 阶段 4: 记忆系统 Agent (高级)
- **目标**: 构建上下文管理
- **技能**: 短期记忆、长期记忆、向量数据库
- **产出**: 能记住历史对话的 Agent

### 阶段 5: 多 Agent 协作 (专家)
- **目标**: 实现 Agent 之间的协同
- **技能**: 任务分解、消息传递、协作模式
- **产出**: 多个 Agent 协作解决复杂任务

## 🏗️ 项目结构

```
agent_my/
├── .specify/              # SpecKit 配置和模板
│   ├── memory/           # 项目宪章
│   ├── scripts/          # 自动化脚本
│   └── templates/        # 文档模板
├── src/                  # 源代码
│   ├── core/            # 核心抽象 (Agent 基类)
│   ├── llm/             # LLM 接口封装
│   ├── tools/           # 工具函数库
│   ├── memory/          # 记忆系统
│   ├── prompts/         # Prompt 模板管理
│   └── agents/          # 具体 Agent 实现
├── tests/               # 测试代码
│   ├── unit/           # 单元测试
│   ├── integration/    # 集成测试
│   └── e2e/            # 端到端测试
├── docs/                # 文档
│   ├── learning-notes/ # 学习笔记
│   ├── design/         # 设计文档
│   └── api/            # API 文档
├── examples/            # 示例代码
├── openspec/            # OpenSpec 规范文档
└── requirements.txt     # Python 依赖
```

## 🚀 快速开始

### 1. 环境准备

**前置要求**:
- Python 3.9 或更高版本
- pip 包管理器
- Git 版本控制

**安装依赖**:
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
venv\Scripts\activate

# 激活虚拟环境 (Linux/Mac)
source venv/bin/activate

# 安装依赖包
pip install -r requirements.txt
```

### 2. 配置 API 密钥

复制环境变量模板并填入你的 API Key:

```bash
# 复制模板文件
copy .env.example .env

# 编辑 .env 文件,填入你的 API Key
# OPENAI_API_KEY=sk-your-api-key-here
```

**支持的 LLM 提供商**:
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude)
- 其他兼容 OpenAI API 格式的服务

### 3. 运行第一个 Agent

```bash
# 运行 Hello World 示例
python examples/001_hello_agent.py
```

## 📖 开发指南

### 核心原则

本项目遵循 5 条核心原则(详见 [宪章文档](.specify/memory/constitution.md)):

1. **代码可读性优先**: 所有代码配备详细中文注释
2. **渐进式学习路径**: 从简单到复杂,每个阶段独立可运行
3. **测试驱动开发**: 先写测试再写代码 (TDD)
4. **模块化架构**: 低耦合、高内聚、单一职责
5. **知识文档化**: 记录学习过程和设计决策

### 开发工作流

```
1. 需求描述 → 使用 /speckit 命令生成规范
2. 制定计划 → AI 生成实现计划和任务分解
3. 编写测试 → 先写测试用例,确认失败
4. 实现功能 → 编写代码使测试通过
5. 代码审查 → 检查注释、测试覆盖率、宪章合规性
6. 提交代码 → 更新文档和学习笔记
```

### 代码规范

**注释要求**:
```python
def calculate_token_cost(tokens: int, model: str) -> float:
    """
    计算 API 调用的 Token 成本
    
    Args:
        tokens: Token 数量
        model: 模型名称 (如 'gpt-4', 'gpt-3.5-turbo')
    
    Returns:
        float: 成本金额 (美元)
    
    Example:
        >>> calculate_token_cost(1000, 'gpt-4')
        0.03
    
    注意:
        - 价格基于 2024 年标准,可能会变化
        - 输入和输出 Token 价格不同
    """
    # 获取模型的价格配置
    # 不同模型有不同的定价策略
    price_per_1k = MODEL_PRICES.get(model, 0.002)
    
    # 计算总成本 = (Token数 / 1000) * 单价
    return (tokens / 1000) * price_per_1k
```

**测试要求**:
```python
def test_calculate_token_cost():
    """测试 Token 成本计算功能"""
    # Given: 1000 个 Token 和 GPT-4 模型
    tokens = 1000
    model = "gpt-4"
    
    # When: 计算成本
    cost = calculate_token_cost(tokens, model)
    
    # Then: 成本应该是 0.03 美元
    assert cost == 0.03
    
    # 边界情况: 0 Token
    assert calculate_token_cost(0, model) == 0
    
    # 边界情况: 未知模型使用默认价格
    assert calculate_token_cost(1000, "unknown-model") == 0.002
```

## 🧪 测试

### 运行所有测试

```bash
# 运行所有测试
pytest

# 运行测试并显示覆盖率
pytest --cov=src --cov-report=html

# 运行特定测试文件
pytest tests/unit/test_llm.py

# 运行特定测试函数
pytest tests/unit/test_llm.py::test_basic_chat
```

### 测试类型

- **单元测试**: 测试单个函数/类的行为
- **集成测试**: 测试模块之间的交互
- **端到端测试**: 测试完整的用户场景

## 📝 文档

### 快速开始文档
- **📋 项目状态**: `PROJECT_STATUS.md` - **新会话必读**，项目当前进展、已完成功能、运行方法、已知问题
- **🛠️ 技术栈清单**: `TECH_STACK.md` - 所有使用的技术、框架、工具和选型理由

### 开发文档
- **学习笔记**: `docs/learning-notes/` - 每个阶段的学习总结
- **设计文档**: `docs/design/` - 模块设计和架构说明
- **API 文档**: `docs/api/` - 自动生成的 API 参考
- **宪章文档**: `.specify/memory/constitution.md` - 项目核心原则

### SpecKit 规范
- **功能规范**: `specs/005-web-multiuser-architecture/spec.md`
- **实现计划**: `specs/005-web-multiuser-architecture/plan.md`
- **API 契约**: `specs/005-web-multiuser-architecture/contracts/`

## 🛠️ 开发工具

### 代码格式化

```bash
# 使用 black 格式化代码
black src/ tests/

# 使用 black 检查但不修改
black --check src/ tests/
```

### 代码检查

```bash
# 使用 pylint 进行静态检查
pylint src/

# 检查特定文件
pylint src/core/agent.py
```

### 生成文档

```bash
# 使用 mkdocs 生成文档
mkdocs build

# 启动文档服务器
mkdocs serve
```

## 🤝 贡献指南

由于这是个人学习项目,暂不接受外部贡献。但欢迎:

- 提出问题和建议 (Issues)
- 分享你的学习经验
- Fork 项目进行自己的探索

## 📜 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- **SpecKit**: 提供项目管理和文档生成框架
- **CodeMaker**: AI 辅助编程工具
- **OpenAI/Anthropic**: 提供 LLM API 服务

## 📞 联系方式

如有问题或建议,请通过以下方式联系:

- 提交 Issue
- 项目讨论区

---

**最后更新**: 2026-03-23  
**项目状态**: 🚧 初始化阶段 - 正在搭建基础架构
