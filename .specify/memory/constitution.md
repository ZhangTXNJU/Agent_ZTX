<!--
════════════════════════════════════════════════════════════════════════════════
SYNC IMPACT REPORT
════════════════════════════════════════════════════════════════════════════════

📋 VERSION CHANGE
  Old: [TEMPLATE] → New: 1.0.0
  Bump Type: MAJOR (Initial constitution establishment)
  Date: 2026-03-23

📌 MODIFIED PRINCIPLES
  ✓ [PRINCIPLE_1] → I. 代码可读性优先 (Code Readability First)
  ✓ [PRINCIPLE_2] → II. 渐进式学习路径 (Progressive Learning Path)
  ✓ [PRINCIPLE_3] → III. 测试驱动开发 (Test-Driven Development) [不可协商]
  ✓ [PRINCIPLE_4] → IV. 模块化架构 (Modular Architecture)
  ✓ [PRINCIPLE_5] → V. 知识文档化 (Knowledge Documentation)

➕ ADDED SECTIONS
  ✓ 技术约束 (Technical Constraints) - Python 3.9+, pytest, black, pylint
  ✓ 开发工作流 (Development Workflow) - TDD flow, code review checklist
  ✓ 治理规则 (Governance) - Amendment process, versioning policy

🔄 TEMPLATE CONSISTENCY CHECK
  ✅ .specify/templates/plan-template.md
     → Constitution Check section aligned with 5 core principles
     → Complexity Tracking table supports violation justification
  
  ✅ .specify/templates/spec-template.md
     → User Story prioritization supports Progressive Learning (Principle II)
     → Independent testability supports TDD (Principle III)
  
  ✅ .specify/templates/tasks-template.md
     → Test-first workflow supports TDD (Principle III)
     → Modular phase organization supports Modular Architecture (Principle IV)
  
  ⚠️  .specify/templates/commands/*.md
     → No command-specific templates found - generic guidance maintained
  
  ⚠️  Runtime guidance files (README.md, docs/)
     → Not yet created - will be initialized in next steps

📝 FOLLOW-UP TODOs
  1. [ ] Create project README.md with learning roadmap and quick start guide
  2. [ ] Initialize Python project structure (src/, tests/, docs/, examples/)
  3. [ ] Setup requirements.txt with core dependencies (pytest, black, pylint)
  4. [ ] Create first learning module: "001-hello-llm" with sample code
  5. [ ] Generate API documentation template using mkdocs or sphinx
  6. [ ] Create .env.example for API key configuration template

💾 SUGGESTED COMMIT MESSAGE
  docs: establish constitution v1.0.0 for AI Agent learning project
  
  - Define 5 core principles for learning-oriented development
  - Mandate Chinese comments and progressive learning path
  - Enforce TDD with Red-Green-Refactor cycle (non-negotiable)
  - Require modular architecture and knowledge documentation
  - Set Python 3.9+ with pytest/black/pylint as tech stack

════════════════════════════════════════════════════════════════════════════════
-->

# AI Agent 学习项目宪章
<!-- AI Agent Learning Project Constitution -->

## 核心原则
<!-- Core Principles -->

### I. 代码可读性优先 (Code Readability First)

**原则声明**: 所有代码必须配备详细的中文注释,解释函数目的、参数含义、逻辑流程和设计决策。

**具体要求**:
- 每个函数/类必须有文档字符串(docstring),说明功能、参数、返回值和示例
- 关键逻辑处必须有行内注释,解释"为什么"而不仅是"做什么"
- 复杂算法需要配图或伪代码说明
- 变量命名必须清晰表意,优先使用完整单词而非缩写
- 代码审查时可读性权重高于性能优化

**理由**: 作为学习项目,理解代码比运行代码更重要。详细注释是知识传递的关键,帮助回顾和深化理解。

---

### II. 渐进式学习路径 (Progressive Learning Path)

**原则声明**: 功能实现必须遵循由简到繁的顺序,每个阶段都是独立可运行的里程碑。

**具体要求**:
- 每个新功能从最小可行实现(MVP)开始
- 先实现核心流程,再添加错误处理、边界情况和优化
- 每个学习阶段结束时提交可运行的代码和学习总结
- 新增复杂度必须在学习笔记中说明"为什么需要"和"解决了什么问题"
- 禁止跳跃式实现(例如:未掌握基础 Agent 就直接做多 Agent 协作)

**里程碑示例**:
1. 阶段1: 简单 LLM 调用 (Hello World Agent)
2. 阶段2: 带 Prompt 工程的 Agent
3. 阶段3: 带工具调用的 Agent
4. 阶段4: 带记忆的 Agent
5. 阶段5: 多 Agent 协作

**理由**: 循序渐进确保每个概念都被充分理解,避免囫囵吞枣式的学习,建立扎实的知识体系。

---

### III. 测试驱动开发 (Test-Driven Development) [不可协商]

**原则声明**: 所有功能实现必须先编写测试用例,测试通过后才视为完成。

**强制流程**:
1. 根据需求编写测试用例(Given-When-Then 格式)
2. 提交测试代码,由用户或 AI 审核确认测试覆盖需求
3. 运行测试,确认失败(Red)
4. 编写最小代码使测试通过(Green)
5. 重构优化(Refactor)
6. 提交代码和测试报告

**测试类型要求**:
- 单元测试: 每个函数/类的独立测试
- 集成测试: Agent 与 LLM API、工具调用的集成
- 端到端测试: 完整用户场景的模拟

**例外情况**: 探索性编程(Spike)可以先写代码后补测试,但必须在下个任务开始前补齐。

**理由**: TDD 确保代码质量,测试用例本身也是学习文档。对学习者而言,写测试的过程就是理解需求的过程。

---

### IV. 模块化架构 (Modular Architecture)

**原则声明**: 每个功能模块必须独立、可复用、低耦合,遵循单一职责原则。

**架构要求**:
- 目录结构清晰: `src/` 存放源码, `tests/` 存放测试, `docs/` 存放文档, `examples/` 存放示例
- 每个模块提供清晰的接口(API),隐藏实现细节
- 模块间通过接口交互,不直接访问内部实现
- 每个模块可以独立运行和测试
- 禁止循环依赖

**模块组织示例**:
```
src/
├── core/           # 核心抽象(Agent 基类)
├── llm/            # LLM 接口封装
├── tools/          # 工具函数库
├── memory/         # 记忆系统
├── prompts/        # Prompt 模板管理
└── agents/         # 具体 Agent 实现
```

**理由**: 模块化让复杂系统变得可理解、可维护。学习者可以专注一个模块,理解透彻后再组合。

---

### V. 知识文档化 (Knowledge Documentation)

**原则声明**: 所有学习过程、设计决策、踩坑经验必须记录成文档。

**文档要求**:
- **学习笔记**: 每个阶段完成后写学习总结(学到了什么、遇到了什么问题、如何解决)
- **设计文档**: 每个模块的设计思路、架构图、接口说明
- **API 文档**: 自动生成或手写的 API 参考文档
- **示例代码**: 每个功能提供独立的可运行示例
- **FAQ 文档**: 记录常见问题和解决方案

**文档更新策略**:
- 代码变更时同步更新文档
- 每周审查文档完整性
- 过时文档及时归档或删除

**理由**: 文档是学习成果的沉淀,也是未来复习的材料。好的文档让项目可被他人理解和延续。

---

## 技术约束
<!-- Technical Constraints -->

**编程语言**: Python 3.9+ (利用 AI 生态丰富库支持)

**核心依赖**:
- LLM API 客户端: `openai`, `anthropic` 或其他兼容 SDK
- 测试框架: `pytest` + `pytest-cov`(代码覆盖率)
- 文档生成: `mkdocs` 或 `sphinx`
- 代码质量: `black`(格式化) + `pylint`(静态检查)

**禁止事项**:
- 禁止硬编码 API Key(必须使用环境变量或配置文件)
- 禁止提交包含敏感信息的代码或日志
- 禁止使用未经解释的复杂第三方库(需要在文档中说明为何选择)

**性能目标**: 学习阶段优先正确性和可读性,性能优化在功能完善后进行。

---

## 开发工作流
<!-- Development Workflow -->

**功能开发流程**:
1. 用户描述需求 → AI 生成 Feature Spec (`/speckit` 命令)
2. AI 制定实现计划 (Plan) 和任务分解 (Tasks)
3. 按任务顺序: 写测试 → 审核 → 写代码 → 测试通过 → 提交
4. 阶段性总结: 更新学习笔记和文档
5. 代码审查: 检查注释完整性、测试覆盖率、是否符合宪章

**代码审查清单**:
- [ ] 所有函数有中文文档字符串
- [ ] 关键逻辑有行内注释
- [ ] 测试覆盖率 ≥ 80%
- [ ] 通过 `black` 格式化和 `pylint` 检查
- [ ] 更新了相关文档
- [ ] 模块独立性验证通过

**分支策略**:
- `main`: 稳定可运行的学习成果
- `feature/###-name`: 新功能开发分支
- 每个学习阶段合并到 `main` 并打标签(Tag)

---

## 治理规则
<!-- Governance -->

**宪章地位**: 本宪章是项目开发的最高准则,所有代码、文档、流程必须遵守。

**修订流程**:
1. 发现宪章不适用或需要改进时,记录到 Issue
2. 讨论修订提案并更新宪章草案
3. 标注修订理由和影响范围
4. 更新版本号并同步到所有相关模板和文档

**版本规则**:
- **MAJOR**: 移除或重新定义核心原则(如取消 TDD 要求)
- **MINOR**: 新增原则或章节(如增加安全审查流程)
- **PATCH**: 措辞改进、示例更新、格式调整

**合规性检查**:
- 每个功能开发前检查宪章的相关要求
- Plan 模板中包含 "Constitution Check" 环节
- 代码合并前验证宪章合规性

**责任人**: AI 工具(CodeMaker)负责在生成代码时主动遵循宪章,用户负责监督和审查。

**冲突解决**: 宪章要求与实际开发冲突时,优先满足宪章,若确需违反需记录到"复杂度跟踪表"并说明理由。

---


**版本**: 1.0.0 | **批准日期**: 2026-03-23 | **最后修订**: 2026-03-23