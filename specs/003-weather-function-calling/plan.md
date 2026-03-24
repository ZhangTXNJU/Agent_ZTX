# Implementation Plan: AI天气查询助手(Function Calling)

**Branch**: `003-weather-function-calling` | **Date**: 2026-03-24 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-weather-function-calling/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

实现基于Function Calling技术的AI天气查询功能,让AI能够自主决定何时调用天气工具获取实时信息。核心技术包括:
- OpenAI Function Calling API集成(DeepSeek兼容)
- 工具注册和执行系统
- 天气数据获取和解析
- Agent执行循环(多轮工具调用)
- 浏览器自动打开机制

这是项目中第一个使用Function Calling的功能,将为后续更复杂的工具调用(文件操作、网络搜索、代码执行等)奠定架构基础。

## Technical Context

**Language/Version**: Python 3.9+ (项目现有技术栈)  
**Primary Dependencies**: 
- `openai>=1.0.0` (Function Calling API,DeepSeek兼容)
- `httpx>=0.25.0` (HTTP客户端,用于天气API)
- `beautifulsoup4>=4.12.0` (网页解析,获取天气数据)
- `requests>=2.31.0` (备用HTTP库)
- `pydantic>=2.5.0` (数据模型验证)

**Storage**: 
- 工具调用日志: 文件日志(扩展现有loguru系统)
- 天气数据缓存: 可选,内存缓存(5-15分钟)

**Testing**: pytest + pytest-mock (模拟LLM API和HTTP请求)

**Target Platform**: Windows/Linux/Mac桌面环境(CLI应用)

**Project Type**: CLI工具(扩展现有Agent)

**Performance Goals**: 
- 天气查询响应: <10秒(含LLM推理+API调用+网页抓取)
- Function Calling决策: <2秒(LLM推理时间)
- 浏览器打开: <5秒

**Constraints**: 
- 网络依赖: 需要访问DeepSeek API和天气数据源
- 浏览器环境: 需要系统默认浏览器可用
- API限流: 需考虑DeepSeek和天气API的调用限制

**Scale/Scope**: 
- 支持城市: 50+中国主要城市
- 并发支持: 单用户会话(无需考虑并发)
- 工具数量: 初期2个(get_weather, open_browser),可扩展

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### I. 代码可读性优先 ✅
- **要求**: 所有Function Calling相关代码必须有详细中文注释
- **检查**: 
  - 工具注册装饰器说明用途和参数格式
  - 执行循环逻辑配图说明多轮调用流程
  - 天气数据解析步骤有行内注释
- **状态**: 合规 - 新增代码将遵循现有注释标准

### II. 渐进式学习路径 ✅
- **要求**: 从最简单的工具开始,逐步增加复杂度
- **检查**:
  - MVP: 单个天气查询工具 + 基础执行循环
  - 阶段2: 添加浏览器打开工具
  - 阶段3: 添加缓存和错误重试
- **状态**: 合规 - 计划分3个迭代实现

### III. 测试驱动开发 ✅
- **要求**: 先写测试,测试通过才视为完成
- **检查**:
  - 单元测试: 工具注册、工具执行、参数解析
  - 集成测试: LLM Function Calling完整流程
  - Mock测试: 模拟DeepSeek API和HTTP请求
- **状态**: 合规 - 已规划TDD流程

### IV. 模块化架构 ✅
- **要求**: 工具系统独立于现有Agent代码
- **检查**:
  - 新增 `src/tools/` 模块(注册系统+工具实现)
  - 新增 `src/agent/` 模块(执行引擎)
  - 修改 `src/llm/client.py` 支持Function Calling
  - 工具可独立测试和扩展
- **状态**: 合规 - 清晰的模块边界

### V. 知识文档化 ✅
- **要求**: 记录Function Calling学习过程
- **检查**:
  - `research.md`: Function Calling API研究
  - `quickstart.md`: 工具开发快速入门
  - `data-model.md`: 数据结构设计
  - 学习笔记: 记录踩坑和解决方案
- **状态**: 合规 - 文档规划完整

**总体评估**: ✅ **通过所有宪章要求** - 可进入Phase 0研究阶段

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
src/
├── core/                    # 核心模块(已存在)
│   ├── config.py           # ✅ 已实现
│   ├── logger.py           # ✅ 已实现
│   └── message.py          # ✅ 已实现
│
├── llm/                     # LLM集成(已存在)
│   ├── client.py           # 🔧 需修改: 添加chat_with_tools方法
│   └── exceptions.py       # ✅ 已实现
│
├── cli/                     # CLI界面(已存在)
│   ├── interface.py        # 🔧 需修改: 集成AgentExecutor
│   └── formatter.py        # ✅ 已实现
│
├── storage/                 # 存储层(已存在)
│   ├── models.py           # ✅ 已实现
│   └── file_storage.py     # ✅ 已实现
│
├── tools/                   # ⭐ 新增: 工具系统
│   ├── __init__.py         # 导出ToolRegistry
│   ├── registry.py         # 工具注册中心
│   ├── base.py             # 工具基类和装饰器
│   ├── weather.py          # 天气查询工具
│   └── browser.py          # 浏览器打开工具
│
└── agent/                   # ⭐ 新增: Agent执行引擎
    ├── __init__.py
    ├── executor.py          # AgentExecutor主类
    └── models.py            # ToolCall等数据模型

tests/
├── unit/                    # 单元测试
│   ├── test_tool_registry.py
│   ├── test_weather_tool.py
│   └── test_agent_executor.py
│
├── integration/             # 集成测试
│   ├── test_function_calling.py
│   └── test_weather_flow.py
│
└── fixtures/                # 测试数据
    ├── mock_llm_responses.json
    └── mock_weather_data.json
```

**Structure Decision**: 采用单项目结构(Option 1),在现有Agent项目基础上扩展。核心理由:
1. **兼容现有**: 利用已有的config、logger、llm、cli模块
2. **模块化**: 新功能封装在独立的`tools/`和`agent/`目录
3. **可扩展**: 工具注册系统支持未来添加更多工具(搜索、文件、代码执行等)
4. **低耦合**: CLI通过AgentExecutor调用工具,工具系统可独立测试

## Complexity Tracking

> **无需填写** - 本功能无宪章违规项

所有设计决策符合宪章要求:
- 模块化架构清晰
- TDD流程完整
- 渐进式实现路径
- 中文注释标准
- 知识文档化
