# Tasks: AI天气查询助手(Function Calling)

**Input**: Design documents from `/specs/003-weather-function-calling/`
**Prerequisites**: plan.md (技术架构), spec.md (用户故事), research.md (技术调研)

**Tests**: 本项目遵循TDD原则,所有测试任务都是必需的,必须在实现之前编写并确保失败。

**Organization**: 任务按用户故事组织,使每个故事可以独立实现和测试。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 可并行执行(不同文件,无依赖)
- **[Story]**: 任务所属的用户故事(US1, US2, US3, US4)
- 描述中包含精确的文件路径

## Path Conventions

本项目采用单项目结构:
- 源代码: `src/` (项目根目录)
- 测试: `tests/` (项目根目录)
- 配置: 项目根目录

---

## Phase 1: Setup (项目初始化)

**目的**: 创建Function Calling功能所需的基础项目结构和依赖配置

- [ ] T001 在requirements.txt中添加Function Calling所需依赖(beautifulsoup4, httpx)
- [ ] T002 [P] 创建src/tools/目录及__init__.py
- [ ] T003 [P] 创建src/agent/目录及__init__.py
- [ ] T004 [P] 创建tests/unit/目录结构
- [ ] T005 [P] 创建tests/integration/目录结构
- [ ] T006 [P] 创建tests/fixtures/目录并添加__init__.py

---

## Phase 2: Foundational (核心基础设施)

**目的**: 实现Function Calling的核心基础设施,所有用户故事都依赖这些组件

**⚠️ 关键**: 此阶段必须完成后,才能开始任何用户故事的实现

### 2.1 数据模型层

- [ ] T007 [P] 创建src/agent/models.py,定义ToolCall和ToolResult数据模型
- [ ] T008 [P] 在src/tools/base.py中定义工具基类BaseTool和装饰器

### 2.2 工具注册系统

- [ ] T009 在src/tools/registry.py中实现ToolRegistry单例类(工具注册中心)
- [ ] T010 在src/tools/__init__.py中导出ToolRegistry实例供全局使用

### 2.3 LLM客户端扩展

- [ ] T011 在src/llm/client.py中添加chat_with_tools方法支持Function Calling
- [ ] T012 在src/llm/client.py中添加_parse_tool_calls方法解析tool_calls响应

### 2.4 Agent执行引擎

- [ ] T013 在src/agent/executor.py中实现AgentExecutor类(ReAct执行循环)
- [ ] T014 在src/agent/__init__.py中导出AgentExecutor

### 2.5 基础测试

- [ ] T015 [P] 编写tests/unit/test_tool_registry.py测试工具注册功能
- [ ] T016 [P] 编写tests/unit/test_agent_models.py测试数据模型序列化
- [ ] T017 编写tests/unit/test_llm_function_calling.py测试LLM的Function Calling方法

**检查点**: 基础设施就绪 - 现在可以开始并行实现用户故事

---

## Phase 3: User Story 1 - 询问当前天气并获得答案 (Priority: P1) 🎯 MVP

**目标**: 用户可以在对话中询问天气,AI自动调用工具获取实时天气信息并用自然语言回复

**独立测试**: 输入"今天天气怎么样?",验证AI能返回包含温度、天气状况的自然语言回复

### 3.1 测试先行(TDD)

> **注意: 这些测试必须先写,并确保在实现前失败**

- [ ] T018 [P] [US1] 创建tests/fixtures/mock_weather_data.json模拟天气API响应
- [ ] T019 [P] [US1] 编写tests/unit/test_weather_tool.py测试天气工具的数据解析逻辑
- [ ] T020 [US1] 编写tests/integration/test_weather_query_flow.py测试完整天气查询流程

### 3.2 天气工具实现

- [ ] T021 [US1] 在src/tools/weather.py中创建城市编码映射表CITY_CODES(50+主要城市)
- [ ] T022 [US1] 在src/tools/weather.py中实现get_weather工具函数(网页抓取+数据解析)
- [ ] T023 [US1] 使用@tool_registry.register装饰器注册get_weather工具
- [ ] T024 [US1] 在get_weather中添加错误处理(网络失败、解析失败、城市不存在)

### 3.3 CLI集成

- [ ] T025 [US1] 在src/cli/interface.py中集成AgentExecutor替代原有的简单chat循环
- [ ] T026 [US1] 在src/cli/interface.py中添加工具调用的可视化提示(如"🔧 正在查询天气...")
- [ ] T027 [US1] 更新main.py将AgentExecutor注入到CLIInterface

### 3.4 验证和调试

- [ ] T028 [US1] 运行pytest tests/unit/test_weather_tool.py确保所有单元测试通过
- [ ] T029 [US1] 运行pytest tests/integration/test_weather_query_flow.py确保集成测试通过
- [ ] T030 [US1] 手动测试: 运行python main.py,输入"北京天气怎么样?"验证端到端流程

**检查点**: 用户故事1应该完全可用,可以独立测试天气查询功能

---

## Phase 4: User Story 2 - 指定城市查询天气 (Priority: P1)

**目标**: 用户可以指定任意支持的城市名称查询天气,AI能正确识别并返回对应城市的天气

**独立测试**: 输入"上海今天天气如何?"、"广州的天气怎么样?",验证返回对应城市天气

### 4.1 测试先行(TDD)

- [ ] T031 [P] [US2] 编写tests/unit/test_city_parsing.py测试城市名称提取和规范化
- [ ] T032 [US2] 编写tests/integration/test_multi_city_queries.py测试多城市查询场景

### 4.2 城市识别增强

- [ ] T033 [US2] 在src/tools/weather.py中实现normalize_city_name函数(处理"北京市"→"北京")
- [ ] T034 [US2] 在src/tools/weather.py中扩展CITY_CODES映射表,添加城市别名支持
- [ ] T035 [US2] 在get_weather工具中添加城市未识别时的友好错误提示

### 4.3 LLM参数提取优化

- [ ] T036 [US2] 更新src/tools/weather.py中get_weather的工具描述,明确city参数格式要求
- [ ] T037 [US2] 在src/agent/executor.py中添加工具参数验证逻辑

### 4.4 验证

- [ ] T038 [US2] 运行pytest tests/unit/test_city_parsing.py确保城市识别测试通过
- [ ] T039 [US2] 运行pytest tests/integration/test_multi_city_queries.py确保多城市测试通过
- [ ] T040 [US2] 手动测试: 依次询问"上海"、"广州"、"深圳"天气,验证结果正确

**检查点**: 用户故事1和2都应该独立工作,支持默认城市和指定城市查询

---

## Phase 5: User Story 3 - 天气信息的智能总结 (Priority: P2)

**目标**: AI不仅提供天气数据,还能根据天气情况给出实用建议(如带伞、穿衣)

**独立测试**: 询问天气后,验证回复中包含实用建议(如"今天有雨,记得带伞")

### 5.1 测试先行(TDD)

- [ ] T041 [P] [US3] 创建tests/fixtures/mock_llm_responses.json模拟LLM的智能总结响应
- [ ] T042 [US3] 编写tests/integration/test_weather_suggestions.py测试建议生成场景

### 5.2 增强天气数据

- [ ] T043 [US3] 在src/tools/weather.py中扩展get_weather返回数据,添加湿度、风力、空气质量
- [ ] T044 [US3] 在src/tools/weather.py中更新工具描述,告诉LLM如何利用这些数据生成建议

### 5.3 System Prompt优化

- [ ] T045 [US3] 在src/agent/executor.py中添加system_prompt,指导LLM生成实用建议
- [ ] T046 [US3] 在system_prompt中提供建议模板(如"气温<10℃→建议保暖")

### 5.4 验证

- [ ] T047 [US3] 运行pytest tests/integration/test_weather_suggestions.py确保建议生成测试通过
- [ ] T048 [US3] 手动测试: 询问多种天气场景(晴天、雨天、低温),验证建议准确性

**检查点**: 所有P1和P2故事独立工作,AI能提供数据+建议的完整回复

---

## Phase 6: User Story 4 - 浏览器自动打开天气网页 (Priority: P3)

**目标**: 查询天气时,系统自动在浏览器中打开中国气象局官网,方便查看详细信息

**独立测试**: 询问天气后,验证系统是否在浏览器中打开了https://weather.cma.cn

### 6.1 测试先行(TDD)

- [ ] T049 [P] [US4] 编写tests/unit/test_browser_tool.py测试浏览器打开工具
- [ ] T050 [US4] 编写tests/integration/test_browser_opening.py测试浏览器调用场景

### 6.2 浏览器工具实现

- [ ] T051 [US4] 在src/tools/browser.py中实现open_weather_page工具函数(使用webbrowser模块)
- [ ] T052 [US4] 使用@tool_registry.register装饰器注册open_weather_page工具
- [ ] T053 [US4] 在open_weather_page中添加错误处理和降级逻辑(浏览器不可用时不影响主功能)

### 6.3 多工具协作

- [ ] T054 [US4] 在src/agent/executor.py中优化多轮工具调用逻辑,支持先调用get_weather再调用open_weather_page
- [ ] T055 [US4] 更新src/tools/weather.py的工具描述,建议LLM在查询天气时同时打开浏览器

### 6.4 验证

- [ ] T056 [US4] 运行pytest tests/unit/test_browser_tool.py确保浏览器工具测试通过
- [ ] T057 [US4] 运行pytest tests/integration/test_browser_opening.py确保集成测试通过
- [ ] T058 [US4] 手动测试: 询问天气,验证浏览器是否自动打开正确的网页

**检查点**: 所有4个用户故事都应该独立且协同工作

---

## Phase 7: Polish & Cross-Cutting Concerns (完善和横切关注点)

**目的**: 影响多个用户故事的改进和优化

### 7.1 性能优化

- [ ] T059 [P] 在src/tools/weather.py中实现WeatherCache类(内存缓存,TTL=15分钟)
- [ ] T060 在src/tools/weather.py的get_weather中集成缓存逻辑

### 7.2 错误处理和日志

- [ ] T061 [P] 在src/agent/executor.py中添加工具调用超时控制(10秒)
- [ ] T062 [P] 在src/tools/registry.py中添加工具执行日志记录
- [ ] T063 在src/agent/executor.py中添加执行循环的详细日志(每轮推理状态)

### 7.3 文档和验证

- [ ] T064 [P] 创建specs/003-weather-function-calling/quickstart.md快速开始文档
- [ ] T065 [P] 更新README.md,添加Function Calling功能说明和使用示例
- [ ] T066 运行完整测试套件: pytest tests/ -v确保所有测试通过
- [ ] T067 执行手动测试清单,验证所有4个用户故事的验收场景

### 7.4 代码质量

- [ ] T068 [P] 代码审查: 确保所有新代码有详细中文注释
- [ ] T069 [P] 重构: 提取重复代码到公共工具函数
- [ ] T070 运行linter检查代码规范: ruff check src/ tests/

---

## Dependencies & Execution Order (依赖和执行顺序)

### Phase Dependencies (阶段依赖)

- **Setup (Phase 1)**: 无依赖 - 可立即开始
- **Foundational (Phase 2)**: 依赖Setup完成 - **阻塞所有用户故事**
- **User Stories (Phase 3-6)**: 全部依赖Foundational阶段完成
  - 用户故事可以并行实现(如果有多个开发者)
  - 或按优先级顺序实现(P1 → P1 → P2 → P3)
- **Polish (Phase 7)**: 依赖所有期望的用户故事完成

### User Story Dependencies (用户故事依赖)

- **User Story 1 (P1)**: 可在Foundational完成后开始 - 无其他故事依赖
- **User Story 2 (P1)**: 可在Foundational完成后开始 - 依赖US1的基础结构
- **User Story 3 (P2)**: 可在Foundational完成后开始 - 扩展US1/US2,但独立可测
- **User Story 4 (P3)**: 可在Foundational完成后开始 - 与US1协作,但独立可测

### Within Each User Story (故事内部依赖)

- 测试必须在实现之前编写并失败
- 数据结构(models)在服务(services)之前
- 工具实现在CLI集成之前
- 核心实现在集成测试之前
- 完成当前故事后再进入下一优先级

### Parallel Opportunities (并行机会)

- Setup阶段: T002, T003, T004, T005, T006可并行
- Foundational阶段: T007与T008, T015与T016可并行
- User Story 1: T018与T019, T028与T029可并行
- User Story 2: T031与T032, T038与T039可并行
- 不同用户故事可由不同开发者并行开发
- Polish阶段: T059, T061, T062, T064, T065, T068, T069可并行

---

## Parallel Example: User Story 1 (并行示例)

```bash
# 同时启动User Story 1的所有测试:
Task: "创建tests/fixtures/mock_weather_data.json模拟天气API响应"
Task: "编写tests/unit/test_weather_tool.py测试天气工具的数据解析逻辑"

# 测试通过后,并行验证:
Task: "运行pytest tests/unit/test_weather_tool.py确保所有单元测试通过"
Task: "运行pytest tests/integration/test_weather_query_flow.py确保集成测试通过"
```

---

## Implementation Strategy (实现策略)

### MVP First (仅User Story 1)

1. 完成Phase 1: Setup
2. 完成Phase 2: Foundational (关键 - 阻塞所有故事)
3. 完成Phase 3: User Story 1
4. **停止并验证**: 独立测试User Story 1
5. 如果准备好,部署/演示

### Incremental Delivery (增量交付)

1. 完成Setup + Foundational → 基础就绪
2. 添加User Story 1 → 独立测试 → 部署/演示(MVP!)
3. 添加User Story 2 → 独立测试 → 部署/演示
4. 添加User Story 3 → 独立测试 → 部署/演示
5. 添加User Story 4 → 独立测试 → 部署/演示
6. 每个故事都增加价值,不破坏之前的故事

### Parallel Team Strategy (并行团队策略)

如果有多个开发者:

1. 团队一起完成Setup + Foundational
2. Foundational完成后:
   - 开发者A: User Story 1
   - 开发者B: User Story 2
   - 开发者C: User Story 3 + User Story 4
3. 故事独立完成和集成

---

## Notes (注意事项)

- [P] 标记的任务 = 不同文件,无依赖,可并行
- [Story] 标签将任务映射到特定用户故事,便于追踪
- 每个用户故事应该独立可完成和可测试
- 在实现前验证测试失败
- 每个任务或逻辑组完成后提交
- 在任何检查点停止以独立验证故事
- 避免: 模糊任务、同文件冲突、破坏独立性的跨故事依赖

---

## Summary (总结)

**总任务数**: 70个任务

**各用户故事任务数**:
- Setup: 6个任务
- Foundational: 11个任务(关键阻塞)
- User Story 1 (P1): 13个任务 🎯 MVP
- User Story 2 (P1): 10个任务
- User Story 3 (P2): 8个任务
- User Story 4 (P3): 10个任务
- Polish: 12个任务

**并行机会**: 
- Setup阶段: 5个并行任务
- Foundational阶段: 4个并行任务
- User Story阶段: 每个故事内2-4个并行任务
- Polish阶段: 7个并行任务

**独立测试标准**:
- US1: 输入天气查询,验证AI返回自然语言天气信息
- US2: 指定不同城市,验证返回对应城市天气
- US3: 验证回复包含实用建议(带伞、穿衣等)
- US4: 验证浏览器自动打开天气网页

**建议MVP范围**: Phase 1 + Phase 2 + Phase 3 (User Story 1)

**格式验证**: ✅ 所有任务遵循检查清单格式(checkbox + ID + 标签 + 文件路径)
