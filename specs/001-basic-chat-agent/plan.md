# Implementation Plan: 基础对话 Agent

**Branch**: `001-basic-chat-agent` | **Date**: 2026-03-23 | **Spec**: [spec.md](spec.md)  
**Input**: Feature specification from `/specs/001-basic-chat-agent/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

**核心需求**: 创建一个命令行对话 Agent,支持 OpenAI API 集成、会话内上下文记忆(10轮)和对话历史保存,作为学习 Agent 开发的第一个功能。

**技术方案**:
- 使用 Python 3.9+ 作为主语言
- 通过 OpenAI SDK 集成 GPT-3.5-turbo 模型
- 实现简单的消息队列管理上下文记忆(滑动窗口)
- 使用 JSON 格式持久化对话历史到本地文件
- 遵循 TDD 原则,测试先行
- 所有代码配备详细中文注释

## Technical Context

**Language/Version**: Python 3.9+  
**Primary Dependencies**: 
- `openai>=1.0.0` - OpenAI 官方 SDK
- `python-dotenv>=1.0.0` - 环境变量管理
- `pydantic>=2.5.0` - 数据验证和配置
- `pytest>=8.0.0` - 测试框架
- `pytest-cov>=4.1.0` - 测试覆盖率
- `loguru>=0.7.0` - 日志库
- `rich>=13.7.0` - 终端美化输出

**Storage**: 本地文件系统(JSON 格式对话历史,存储在 `data/conversations/` 目录)  
**Testing**: pytest + pytest-cov (目标覆盖率 80%+)  
**Target Platform**: Windows/Linux/macOS 命令行环境  
**Project Type**: CLI 应用(命令行交互工具)  
**Performance Goals**: 
- 启动时间 < 5 秒
- API 响应时间 < 3 秒(简单问题)
- 支持 20+ 轮连续对话无性能下降
**Constraints**: 
- 单用户单会话(无并发要求)
- 上下文窗口限制 10 轮对话
- 仅文本输入输出(无多模态)
- API 调用依赖网络连接
**Scale/Scope**: 
- 单机单用户学习项目
- 预期对话历史文件 < 1000 个
- 每个对话文件 < 100KB

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

基于项目宪章(`.specify/memory/constitution.md`)的 5 条核心原则进行合规性检查:

### ✅ Principle I: 代码可读性优先

**要求**: 所有代码配备详细中文注释,解释函数目的、参数、逻辑和设计决策。

**合规性检查**:
- [x] 每个模块、类、函数都将包含中文 docstring
- [x] 关键逻辑处添加行内注释解释"为什么"
- [x] 变量命名使用完整单词(如 `conversation_history` 而非 `conv_hist`)
- [x] 代码审查时将检查注释完整性

**状态**: ✅ **符合** - 将在实现阶段强制执行

---

### ✅ Principle II: 渐进式学习路径

**要求**: 从最小可行实现开始,每个阶段独立可运行。

**合规性检查**:
- [x] P1 用户故事(基础对话)是独立 MVP
- [x] P2(上下文记忆)是在 P1 基础上的增强
- [x] P3(历史保存)是可选的持久化功能
- [x] 每个优先级完成后都有可运行的程序

**状态**: ✅ **符合** - 用户故事已按优先级排序,支持渐进式开发

---

### ⚠️ Principle III: 测试驱动开发 [不可协商]

**要求**: 先编写测试用例,测试失败后再实现代码。

**合规性检查**:
- [x] 将为每个用户故事编写测试用例
- [x] 测试用例覆盖 Given-When-Then 场景
- [x] 单元测试 + 集成测试 + E2E 测试
- [x] 目标覆盖率 80%+ (SC-008)
- [x] 遵循 Red-Green-Refactor 流程

**状态**: ✅ **符合** - TDD 将在任务分解阶段体现(测试任务先于实现任务)

**注意**: 这是不可协商原则,必须严格遵守。

---

### ✅ Principle IV: 模块化架构

**要求**: 每个模块独立、可复用、低耦合。

**合规性检查**:
- [x] 目录结构遵循宪章建议(`src/`, `tests/`, `docs/`, `examples/`)
- [x] 模块职责明确:
  - `src/core/` - Agent 基类和配置
  - `src/llm/` - OpenAI API 封装
  - `src/cli/` - 命令行交互界面
  - `src/storage/` - 对话历史保存
- [x] 模块间通过接口交互
- [x] 无循环依赖

**状态**: ✅ **符合** - 项目结构将按模块化设计

---

### ✅ Principle V: 知识文档化

**要求**: 学习过程、设计决策、踩坑经验记录成文档。

**合规性检查**:
- [x] 本 Plan 文档记录设计决策
- [x] research.md 将记录技术选型理由
- [x] data-model.md 将记录数据结构设计
- [x] 实现完成后将创建学习笔记
- [x] README 提供使用说明和快速开始

**状态**: ✅ **符合** - 文档框架已建立

---

### 📊 宪章合规性总结

| 原则 | 状态 | 说明 |
|------|------|------|
| I. 代码可读性优先 | ✅ 符合 | 中文注释要求已纳入代码规范 |
| II. 渐进式学习路径 | ✅ 符合 | P1-P3 用户故事支持渐进式开发 |
| III. 测试驱动开发 | ✅ 符合 | TDD 流程将在任务执行中体现 |
| IV. 模块化架构 | ✅ 符合 | 项目结构按模块化设计 |
| V. 知识文档化 | ✅ 符合 | 文档体系完整 |

**总体评估**: ✅ **全部通过** - 可以进入 Phase 0 研究阶段

---

### 复杂度追踪

根据宪章要求,如有违反宪章的设计需要在此说明理由:

| 违规项 | 为何需要 | 更简单方案为何不可行 |
|--------|----------|---------------------|
| 无违规 | - | - |

**结论**: 本功能设计完全符合宪章,无需复杂度豁免。

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
agent_my/
├── src/                          # 源代码目录
│   ├── __init__.py
│   ├── core/                     # 核心模块(Agent 基类和配置)
│   │   ├── __init__.py
│   │   ├── agent.py             # Agent 基类
│   │   ├── config.py            # 配置管理(AgentConfig)
│   │   └── message.py           # Message 数据模型
│   ├── llm/                      # LLM 接口封装
│   │   ├── __init__.py
│   │   ├── client.py            # OpenAI API 客户端封装
│   │   └── exceptions.py        # LLM 相关异常定义
│   ├── cli/                      # 命令行交互界面
│   │   ├── __init__.py
│   │   ├── interface.py         # CLI 主程序和交互循环
│   │   └── formatter.py         # 输出格式化(使用 rich)
│   └── storage/                  # 对话历史保存
│       ├── __init__.py
│       ├── conversation.py      # Conversation 数据模型
│       └── file_storage.py      # 文件持久化实现
│
├── tests/                        # 测试目录
│   ├── __init__.py
│   ├── unit/                     # 单元测试
│   │   ├── test_config.py       # 配置管理测试
│   │   ├── test_message.py      # 消息模型测试
│   │   ├── test_llm_client.py   # LLM 客户端测试
│   │   ├── test_conversation.py # 对话模型测试
│   │   └── test_file_storage.py # 存储测试
│   ├── integration/              # 集成测试
│   │   ├── test_agent_llm.py    # Agent 与 LLM 集成测试
│   │   └── test_full_flow.py    # 完整流程测试
│   └── e2e/                      # 端到端测试
│       └── test_cli_interaction.py  # CLI 交互测试
│
├── data/                         # 数据目录(运行时生成)
│   └── conversations/            # 对话历史保存目录
│
├── docs/                         # 文档目录
│   ├── learning-notes/           # 学习笔记
│   │   └── 001-basic-chat-agent.md
│   └── design/                   # 设计文档
│
├── examples/                     # 示例代码
│   └── basic_usage.py           # 基础使用示例
│
├── logs/                         # 日志目录(运行时生成)
│
├── .env.example                  # 环境变量模板
├── .env                          # 环境变量(用户配置,已忽略)
├── .gitignore                    # Git 忽略规则
├── README.md                     # 项目说明
├── requirements.txt              # Python 依赖
├── main.py                       # 程序入口
└── pytest.ini                    # pytest 配置
```

**Structure Decision**: 

选择 **Option 1: Single Project** 结构,原因:
- 这是学习项目的第一个功能,单项目结构最简单
- 不涉及前后端分离或多平台
- 模块化设计已通过目录划分实现(`core/`, `llm/`, `cli/`, `storage/`)
- 符合宪章的模块化架构原则
- 易于理解和扩展

**核心模块职责**:
- `src/core/`: Agent 基础抽象和数据模型
- `src/llm/`: OpenAI API 封装,隔离 LLM 依赖
- `src/cli/`: 命令行界面,处理用户交互
- `src/storage/`: 对话持久化,独立的存储层
- `tests/`: 三层测试结构(unit/integration/e2e)

## Phase 0: Research & Technology Decisions

详见 [research.md](research.md) - 包含以下内容:
- OpenAI SDK 使用最佳实践
- 上下文记忆管理策略
- 错误处理和重试机制
- 日志记录方案
- 测试策略设计

## Phase 1: Data Model & Contracts

详见:
- [data-model.md](data-model.md) - 数据结构设计
- [contracts/](contracts/) - API 契约定义(如有)
- [quickstart.md](quickstart.md) - 快速开始指南

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| 违规项 | 为何需要 | 更简单方案为何不可行 |
|--------|----------|---------------------|
| 无违规 | - | - |

**结论**: 本功能完全符合宪章,无复杂度豁免需求。
