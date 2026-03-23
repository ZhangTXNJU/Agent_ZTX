# Tasks: 基础对话 Agent

**Feature Branch**: `001-basic-chat-agent`  
**Input**: Design documents from `/specs/001-basic-chat-agent/`  
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, quickstart.md ✅

**Tests**: TDD is REQUIRED per project constitution (Principle III - Non-negotiable). All test tasks are MANDATORY.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

---

## Format: `- [ ] [ID] [P?] [Story?] Description`

- **Checkbox**: `- [ ]` (markdown checkbox)
- **[ID]**: Task ID (T001, T002, T003...)
- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story (US1, US2, US3) - only for user story phases
- **File path**: Exact file path included in description

---

## Phase 1: Setup (项目初始化)

**Purpose**: 创建项目结构和基础配置

- [X] T001 创建项目目录结构 per plan.md (src/, tests/, data/, logs/, docs/, examples/)
- [X] T002 初始化 Python 项目配置文件 pytest.ini 和更新 requirements.txt
- [X] T003 [P] 创建空的 __init__.py 文件在所有模块目录 (src/core/, src/llm/, src/cli/, src/storage/, tests/unit/, tests/integration/, tests/e2e/)
- [X] T004 [P] 创建程序入口文件 main.py 的基础框架
- [X] T005 [P] 配置 loguru 日志系统在 src/core/logger.py

**Checkpoint**: ✅ 项目结构已创建,可以开始基础模块开发

---

## Phase 2: Foundational (基础设施层)

**Purpose**: 核心基础设施,所有用户故事的必需前提

**⚠️ CRITICAL**: 此阶段必须完成后才能开始任何用户故事的实现

### 配置管理

- [X] T006 [P] 编写配置管理测试 tests/unit/test_config.py (测试 AgentConfig 验证规则)
- [X] T007 实现配置管理类 src/core/config.py (AgentConfig with Pydantic)

### 数据模型

- [X] T008 [P] 编写消息模型测试 tests/unit/test_message.py (测试 Message 验证)
- [X] T009 实现消息数据模型 src/core/message.py (Message with Pydantic)
- [ ] T010 [P] 编写对话模型测试 tests/unit/test_conversation.py (测试 Conversation 和滑动窗口)
- [ ] T011 实现对话数据模型 src/storage/conversation.py (Conversation with deque)

### LLM 客户端

- [ ] T012 [P] 编写 LLM 异常定义测试 tests/unit/test_llm_exceptions.py
- [X] T013 实现 LLM 异常类 src/llm/exceptions.py (APIConnectionError, AuthenticationError, etc.)
- [ ] T014 [P] 编写 OpenAI 客户端测试 tests/unit/test_llm_client.py (Mock API 调用)
- [X] T015 实现 OpenAI 客户端 src/llm/client.py (with retry and error handling)

**Checkpoint**: ⚠️ 基础设施部分完成 - User Story 1 (MVP) 可以开始

---

## Phase 3: User Story 1 - 基础对话交互 (Priority: P1) 🎯 MVP

**Goal**: 实现命令行对话界面,用户可以输入问题并获得 AI 回复

**Independent Test**: 启动程序后,输入"你好",Agent 返回有意义的回复,输入"exit"优雅退出

**Why P1**: 这是整个系统的核心功能,是后续所有功能的基础

### 单元测试 (User Story 1)

> **TDD: 先写测试,确保失败(Red)再实现**

- [ ] T016 [P] [US1] 编写 CLI 格式化器测试 tests/unit/test_formatter.py (测试 rich 输出格式)
- [ ] T017 [P] [US1] 编写 CLI 界面测试 tests/unit/test_interface.py (测试用户输入验证和退出命令)

### 实现 (User Story 1)

- [X] T018 [P] [US1] 实现 CLI 格式化器 src/cli/formatter.py (使用 rich 美化输出)
- [X] T019 [US1] 实现 CLI 交互界面 src/cli/interface.py (用户输入循环和命令解析)
- [X] T020 [US1] 实现 main.py 主程序入口 (初始化配置、启动 CLI)
- [X] T021 [US1] 添加输入验证和错误处理到 CLI 界面 (空输入、超长输入)
- [X] T022 [US1] 添加日志记录到关键操作 (启动、用户输入、API 调用、退出)

### 集成测试 (User Story 1)

- [ ] T023 [US1] 编写端到端测试 tests/e2e/test_cli_interaction.py (模拟完整对话流程)

**Checkpoint**: User Story 1 完成 - 可以进行基础对话,输入问题获得回复 ✅

---

## Phase 4: User Story 2 - 上下文记忆对话 (Priority: P2)

**Goal**: Agent 能够记住最近 10 轮对话,实现连贯的多轮对话

**Independent Test**: 先问"我叫张三",然后问"我叫什么名字?",Agent 回答"张三"

**Why P2**: 多轮对话是 Agent 智能性的体现,是在基础对话上的增强功能

### 单元测试 (User Story 2)

> **TDD: 先写测试,确保失败(Red)再实现**

- [ ] T024 [P] [US2] 编写上下文记忆管理测试 tests/unit/test_context_memory.py (测试滑动窗口和消息数量限制)
- [ ] T025 [P] [US2] 编写 Agent 基类测试 tests/unit/test_agent.py (测试上下文管理和消息历史)

### 实现 (User Story 2)

- [ ] T026 [P] [US2] 实现上下文记忆管理器 src/core/context_memory.py (使用 deque 实现滑动窗口)
- [ ] T027 [US2] 实现 Agent 基类 src/core/agent.py (集成 LLM 客户端和上下文记忆)
- [ ] T028 [US2] 更新 CLI 界面以使用 Agent 基类 src/cli/interface.py (替换直接 API 调用)
- [ ] T029 [US2] 添加上下文窗口满时的警告日志

### 集成测试 (User Story 2)

- [ ] T030 [US2] 编写上下文记忆集成测试 tests/integration/test_agent_llm.py (测试多轮对话上下文保持)
- [ ] T031 [US2] 编写完整对话流程测试 tests/integration/test_full_flow.py (测试 10+ 轮对话)

**Checkpoint**: User Story 2 完成 - Agent 能记住上下文并进行连贯对话 ✅

---

## Phase 5: User Story 3 - 对话历史保存 (Priority: P3)

**Goal**: 对话结束时自动保存完整历史到本地 JSON 文件

**Independent Test**: 完成一次对话后退出,检查 data/conversations/ 目录生成了 JSON 文件,内容包含完整对话记录

**Why P3**: 数据持久化的入门功能,为后续长期记忆打基础,前两个功能可独立工作

### 单元测试 (User Story 3)

> **TDD: 先写测试,确保失败(Red)再实现**

- [ ] T032 [P] [US3] 编写文件存储测试 tests/unit/test_file_storage.py (测试 JSON 序列化和文件写入)
- [ ] T033 [P] [US3] 编写存储错误处理测试 (测试磁盘满、权限不足等异常)

### 实现 (User Story 3)

- [ ] T034 [P] [US3] 实现文件存储类 src/storage/file_storage.py (保存 Conversation 到 JSON)
- [ ] T035 [US3] 更新 Conversation 模型添加 end_conversation() 方法 src/storage/conversation.py
- [ ] T036 [US3] 集成文件存储到 CLI 退出流程 src/cli/interface.py (退出时调用保存)
- [ ] T037 [US3] 添加存储失败时的错误处理和提示
- [ ] T038 [US3] 创建 data/conversations/ 目录(如不存在)并添加 .gitkeep

### 集成测试 (User Story 3)

- [ ] T039 [US3] 编写文件存储集成测试 tests/integration/test_storage_integration.py (测试完整保存流程)

**Checkpoint**: User Story 3 完成 - 对话历史自动保存到本地文件 ✅

---

## Phase 6: Polish & Cross-Cutting Concerns (优化和完善)

**Purpose**: 跨功能的改进和文档完善

- [ ] T040 [P] 添加欢迎消息和使用说明到 CLI 启动
- [ ] T041 [P] 实现 Token 计数功能使用 tiktoken 库(可选)
- [ ] T042 [P] 添加成本估算功能(可选)
- [ ] T043 [P] 创建基础使用示例 examples/basic_usage.py
- [ ] T044 [P] 创建学习笔记模板 docs/learning-notes/001-basic-chat-agent.md
- [ ] T045 代码审查和重构(移除重复代码,改进命名)
- [ ] T046 运行完整测试套件并确保 80%+ 覆盖率
- [ ] T047 按照 quickstart.md 验证完整流程
- [ ] T048 [P] 更新 README.md 添加功能说明和使用示例

**Final Checkpoint**: 所有功能完成,项目可交付 🎉

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational) ⚠️ BLOCKS all user stories
    ↓
┌───────────┬──────────────┬──────────────┐
│ Phase 3   │ Phase 4      │ Phase 5      │
│ US1 (P1)  │ US2 (P2)     │ US3 (P3)     │
│ MVP 🎯    │ 上下文记忆    │ 历史保存      │
└───────────┴──────────────┴──────────────┘
    ↓           ↓              ↓
Phase 6 (Polish) - 所有用户故事完成后
```

### User Story Dependencies

- **User Story 1 (P1)**: 依赖 Phase 2 完成 - 无其他用户故事依赖
- **User Story 2 (P2)**: 依赖 Phase 2 完成 + US1 的 CLI 界面 - 需要修改 US1 代码
- **User Story 3 (P3)**: 依赖 Phase 2 完成 - 独立于 US1/US2,可并行开发

### Within Each User Story

**TDD 流程**:
1. **Red**: 写测试 → 运行测试(失败)
2. **Green**: 写实现 → 运行测试(通过)
3. **Refactor**: 重构代码 → 测试仍然通过

**任务顺序**:
- 单元测试 → 实现代码 → 集成测试
- 数据模型 → 业务逻辑 → 界面集成
- 核心功能 → 错误处理 → 日志记录

### Parallel Opportunities

#### Phase 1 (Setup) - 可并行
```bash
T003, T004, T005 可同时进行(不同文件)
```

#### Phase 2 (Foundational) - 部分并行
```bash
# 配置管理(独立)
T006, T007

# 数据模型(独立)
T008, T009, T010, T011

# LLM 客户端(独立)
T012, T013, T014, T015

# 可同时进行的组
Group A: T006, T008, T012 (测试文件)
Group B: T007, T009, T013 (实现文件)
```

#### User Story 1 - 部分并行
```bash
# 测试可并行
T016, T017 可同时编写

# 实现可并行
T018, T019 可同时编写(不同文件)
```

#### User Story 2 - 部分并行
```bash
T024, T025 可同时编写
T026, T027 可同时编写(但 T027 需要 T026 完成才能集成)
```

#### User Story 3 - 部分并行
```bash
T032, T033 可同时编写
```

#### Phase 6 (Polish) - 大部分并行
```bash
T040, T041, T042, T043, T044, T048 可并行(不同文件)
```

---

## Implementation Strategy

### 🎯 Strategy 1: MVP First (推荐学习路径)

适合单人开发,渐进式学习

```
1. Phase 1: Setup (1-2 hours)
   └─> 运行 pytest,确认项目结构正确

2. Phase 2: Foundational (3-4 hours)
   └─> 运行所有单元测试,覆盖率 > 80%

3. Phase 3: User Story 1 - MVP (3-4 hours)
   └─> ✅ MVP CHECKPOINT: 可以进行基础对话
   └─> 运行 python main.py,手动测试
   └─> 提交代码: git commit -m "feat: US1 基础对话交互"

4. STOP and VALIDATE ⛔
   - 按照 quickstart.md 完整验证
   - 确认测试覆盖率 > 80%
   - 体验基础对话功能
   - 决定是否继续 US2/US3

5. Phase 4: User Story 2 (2-3 hours)
   └─> 运行多轮对话测试
   └─> 提交代码: git commit -m "feat: US2 上下文记忆"

6. Phase 5: User Story 3 (1-2 hours)
   └─> 验证 JSON 文件生成
   └─> 提交代码: git commit -m "feat: US3 历史保存"

7. Phase 6: Polish (1-2 hours)
   └─> 最终验证和文档更新
```

**总预计时间**: 12-18 小时(分 3-5 天完成)

---

### 🚀 Strategy 2: Incremental Delivery (快速迭代)

适合快速验证,每个故事独立交付

```
Day 1: Setup + Foundational
  └─> 完成 Phase 1, Phase 2
  └─> 所有单元测试通过

Day 2: MVP (User Story 1)
  └─> 完成 Phase 3
  └─> ✅ 可演示基础对话
  └─> Tag: v0.1.0-mvp

Day 3: Context Memory (User Story 2)
  └─> 完成 Phase 4
  └─> ✅ 可演示多轮对话
  └─> Tag: v0.2.0

Day 4: Persistence (User Story 3)
  └─> 完成 Phase 5
  └─> ✅ 可演示历史保存
  └─> Tag: v0.3.0

Day 5: Polish
  └─> 完成 Phase 6
  └─> ✅ 项目完全可交付
  └─> Tag: v1.0.0
```

---

### 👥 Strategy 3: Parallel Team (多人协作)

适合团队开发(不推荐学习项目)

```
Week 1:
  全员: Phase 1 + Phase 2 (结对编程)

Week 2: (Foundation 完成后并行)
  Developer A: User Story 1
  Developer B: User Story 2
  Developer C: User Story 3
  
Week 3:
  集成所有 User Stories
  Phase 6: Polish
```

---

## Validation Checklist (完成度检查)

### Phase 2 完成标准
- [ ] 所有单元测试通过 (T006-T015)
- [ ] 测试覆盖率 > 80%
- [ ] 可以创建 AgentConfig, Message, Conversation 对象
- [ ] OpenAI 客户端可以成功调用 API(或 Mock 测试通过)
- [ ] 日志系统正常工作

### User Story 1 完成标准
- [ ] 可以运行 `python main.py` 启动程序
- [ ] 输入问题后能得到 AI 回复
- [ ] 输入"exit"可以优雅退出
- [ ] 空输入、超长输入有友好提示
- [ ] 所有测试通过(T016-T023)
- [ ] E2E 测试可以模拟完整对话

### User Story 2 完成标准
- [ ] 可以进行多轮对话,Agent 记住上下文
- [ ] 超过 10 轮后,最早的对话被自动删除
- [ ] 上下文窗口满时有日志警告
- [ ] 所有测试通过(T024-T031)
- [ ] 集成测试验证了上下文记忆功能

### User Story 3 完成标准
- [ ] 退出时自动保存对话历史
- [ ] JSON 文件格式正确,包含所有必要字段
- [ ] 文件命名符合规范(时间戳 + UUID)
- [ ] 存储失败时有友好错误提示
- [ ] 所有测试通过(T032-T039)
- [ ] 可以手动打开 JSON 文件查看内容

### 最终交付标准
- [ ] 所有 48 个任务完成
- [ ] 测试覆盖率 > 80%
- [ ] 按 quickstart.md 完整流程可运行
- [ ] README.md 包含功能说明
- [ ] 学习笔记已记录关键知识点
- [ ] 代码包含详细中文注释
- [ ] Git 历史清晰(每个任务/功能一个 commit)

---

## Notes (开发注意事项)

### TDD 流程(不可协商)
```
每个任务:
  1. 写测试(应该失败 - Red)
  2. 运行测试确认失败
  3. 写最少代码让测试通过(Green)
  4. 重构代码(Refactor)
  5. 再次运行测试确认通过
  6. 提交代码
```

### 代码规范
- ✅ 所有代码必须有详细中文注释(Constitution Principle I)
- ✅ 函数/类必须有 docstring 说明用途、参数、返回值
- ✅ 关键逻辑必须有行内注释解释"为什么"
- ✅ 变量名使用完整单词,避免缩写

### Git Commit 规范
```bash
# 功能实现
git commit -m "feat: [US1] 实现 CLI 交互界面"

# 测试
git commit -m "test: [US1] 添加 CLI 界面单元测试"

# 修复
git commit -m "fix: [US2] 修复上下文窗口计数错误"

# 文档
git commit -m "docs: 更新 README 添加使用说明"

# 重构
git commit -m "refactor: 提取公共配置到 config.py"
```

### 测试运行
```bash
# 运行所有测试
pytest

# 运行指定模块
pytest tests/unit/test_config.py -v

# 运行带覆盖率
pytest --cov=src --cov-report=html

# 只运行标记的测试
pytest -m "not integration"  # 跳过集成测试
```

### 常见陷阱
- ❌ 不要跳过测试直接写实现(违反 TDD)
- ❌ 不要在一个任务中修改多个无关文件
- ❌ 不要硬编码配置(使用环境变量)
- ❌ 不要忽略测试失败继续开发
- ❌ 不要复制粘贴代码不理解

### 每日工作流
```
1. 拉取最新代码: git pull
2. 选择下一个任务(按顺序或选择 [P] 任务)
3. 创建分支(可选): git checkout -b task/T001
4. 写测试 → 运行(Red)
5. 写实现 → 运行(Green)
6. 重构 → 运行(仍 Green)
7. 提交: git commit -m "feat: ..."
8. 合并: git checkout main && git merge task/T001
9. 重复
```

---

## Summary (任务统计)

**总任务数**: 48 个任务

**按阶段分布**:
- Phase 1 (Setup): 5 tasks
- Phase 2 (Foundational): 10 tasks ⚠️ 阻塞所有用户故事
- Phase 3 (User Story 1 - P1): 8 tasks 🎯 MVP
- Phase 4 (User Story 2 - P2): 8 tasks
- Phase 5 (User Story 3 - P3): 8 tasks
- Phase 6 (Polish): 9 tasks

**并行机会**:
- Phase 1: 3 tasks 可并行
- Phase 2: 6 tasks 可并行(分组)
- Phase 3: 4 tasks 可并行(测试 + 实现)
- Phase 4: 4 tasks 可并行
- Phase 5: 2 tasks 可并行
- Phase 6: 6 tasks 可并行

**测试任务**: 21 个测试任务 (44% 测试覆盖)
**实现任务**: 27 个实现任务 (56%)

**预计时间**: 
- 单人开发: 12-18 小时
- MVP only (Phase 1-3): 6-10 小时
- Full feature: 15-20 小时

**MVP 范围** (推荐首次实现):
- Phase 1: Setup
- Phase 2: Foundational
- Phase 3: User Story 1
- **Total**: 23 tasks, 6-10 hours

---

**🎯 建议**: 先完成 MVP (Phase 1-3),运行并体验基础对话功能,确认理解了整个流程后,再继续 User Story 2 和 3。

**📖 开始**: 从 T001 开始,严格遵循 TDD 流程,每完成一个任务就提交代码!

**🚀 Ready to code!**
