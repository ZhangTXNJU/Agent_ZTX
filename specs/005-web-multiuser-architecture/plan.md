# Implementation Plan: Web Multi-User Architecture

**Branch**: `005-web-multiuser-architecture` | **Date**: 2026-03-26 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/005-web-multiuser-architecture/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

将当前的CLI智能体应用转变为支持多用户并发访问的Web应用。核心需求包括：

1. **Web界面**：提供基于浏览器的用户界面，无需安装即可使用智能体
2. **多用户隔离**：支持多个用户同时访问，每个会话独立且互不干扰
3. **高并发架构**：设计支持100-1000并发用户的可扩展架构
4. **实时通信**：通过WebSocket实现流式响应和实时交互

技术方案采用前后端分离架构：后端使用FastAPI提供WebSocket和RESTful API，前端使用现代框架（React/Vue.js）构建响应式UI，使用Redis作为集中式会话存储，通过负载均衡支持水平扩展。

## Technical Context

**Language/Version**: Python 3.9+ (与现有项目保持一致)

**Primary Dependencies**:
- **后端框架**: FastAPI (支持WebSocket和异步处理)
- **前端框架**: NEEDS CLARIFICATION (React vs Vue.js vs 轻量级方案)
- **会话存储**: Redis (集中式会话管理和缓存)
- **ASGI服务器**: Uvicorn (生产级异步服务器)
- **WebSocket**: FastAPI内置支持
- **HTTP客户端**: httpx (替代requests，支持异步)
- **UI组件库**: NEEDS CLARIFICATION (基于前端框架选择)

**Storage**: 
- Redis (会话数据、缓存)
- 文件系统 (对话历史持久化，复用现有的`src/storage/json_storage.py`)
- NEEDS CLARIFICATION: 是否需要引入关系数据库（PostgreSQL/MySQL）用于长期存储

**Testing**: 
- pytest + pytest-asyncio (异步测试)
- pytest-cov (测试覆盖率)
- 前端测试: NEEDS CLARIFICATION (Jest/Vitest取决于前端框架)

**Target Platform**: 
- 后端: Linux/Windows服务器，支持Docker容器化部署
- 前端: 现代浏览器（Chrome、Firefox、Safari、Edge）
- 移动端: 响应式Web（不开发原生App）

**Project Type**: Web Service (前后端分离的全栈应用)

**Performance Goals**: 
- 正常负载（<100并发）: 平均响应时间 < 3秒
- 高负载（100-500并发）: 平均响应时间 < 5秒
- WebSocket消息延迟: < 100ms
- 天气API缓存命中率: ≥ 60%

**Constraints**: 
- 单个会话最大消息数: 100条（防止内存溢出）
- 会话超时: 24小时无活动自动清理
- 单用户请求频率限制: NEEDS CLARIFICATION (例如10次/分钟)
- LLM API超时: 30秒
- WebSocket心跳间隔: NEEDS CLARIFICATION (例如30秒)

**Scale/Scope**: 
- 初期目标: 支持100并发用户
- 扩展目标: 支持500-1000并发用户（通过水平扩展）
- 预计代码规模: 新增约2000-3000行（后端1500行，前端1500行）
- 预计文件数: 新增约30个文件

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

根据项目宪章（constitution.md v1.0.0）检查本功能的合规性：

### ✅ I. 代码可读性优先 (Code Readability First)

**合规状态**: PASS

**计划措施**:
- 所有后端API函数配备中文docstring，说明功能、参数、返回值
- WebSocket处理逻辑添加详细注释，解释状态管理和消息流转
- 前端组件添加注释，说明交互逻辑和状态管理
- 关键异步代码（async/await）添加注释解释并发控制
- Redis操作添加注释说明数据结构和过期策略

### ✅ II. 渐进式学习路径 (Progressive Learning Path)

**合规状态**: PASS

**计划措施**:
- **阶段1 (P1 - MVP)**: 先实现单用户Web界面，能够通过浏览器与智能体对话（复用现有Agent引擎）
- **阶段2 (P2)**: 添加会话管理和多用户隔离，引入Redis存储
- **阶段3 (P2)**: 完善响应式UI和流式响应显示
- **阶段4 (P3)**: 优化并发性能，添加负载均衡支持
- 每个阶段完成后提交可运行的代码和学习总结（记录到`docs/learning-notes/005-web-architecture.md`）

**与User Story优先级对齐**: P1（基础Web交互）→ P2（多用户+UI）→ P3（高并发）

### ✅ III. 测试驱动开发 (Test-Driven Development) [不可协商]

**合规状态**: PASS

**计划措施**:
- **后端测试**:
  - 单元测试: 每个API端点、WebSocket处理器、会话管理函数
  - 集成测试: FastAPI + Redis + Agent引擎的集成
  - 端到端测试: 模拟完整的用户对话流程
- **前端测试**:
  - 组件测试: UI组件的渲染和交互
  - 集成测试: WebSocket连接和消息处理
  - E2E测试: 使用Playwright/Cypress模拟用户操作
- **TDD流程**: 先写测试用例（例如`test_websocket_connection()`），运行确认失败，再实现功能使测试通过
- **目标覆盖率**: ≥ 80%

### ✅ IV. 模块化架构 (Modular Architecture)

**合规状态**: PASS

**计划措施**:
- **后端模块化**:
  - `src/web/` 新增Web相关代码，不修改现有`src/agent/`和`src/tools/`
  - `src/web/api/` 存放FastAPI路由和端点
  - `src/web/websocket/` 存放WebSocket处理逻辑
  - `src/web/session/` 存放会话管理（Redis操作）
  - `src/web/middleware/` 存放速率限制、CORS等中间件
- **前端模块化**:
  - `frontend/src/components/` 独立的UI组件（聊天框、消息列表等）
  - `frontend/src/services/` WebSocket客户端和API调用封装
  - `frontend/src/hooks/` 可复用的React Hooks（如果选择React）
- **接口清晰**: 现有Agent引擎通过明确的函数调用接口（`executor.run()`）被Web层调用，不直接修改Agent代码
- **无循环依赖**: Web层依赖Agent层，但Agent层不知道Web层存在

### ✅ V. 知识文档化 (Knowledge Documentation)

**合规状态**: PASS

**计划措施**:
- **学习笔记**: 完成后记录到`docs/learning-notes/005-web-architecture.md`，包括：
  - FastAPI + WebSocket工作原理
  - Redis会话管理实践
  - 前后端通信协议设计
  - 负载均衡和水平扩展原理
- **设计文档**: 在`specs/005-web-multiuser-architecture/`中生成：
  - `data-model.md`: 会话、消息等实体设计
  - `contracts/`: WebSocket消息格式、API接口定义（OpenAPI规范）
  - `quickstart.md`: 本地启动指南和部署说明
- **API文档**: 使用FastAPI自动生成的Swagger UI（`/docs`端点）
- **示例代码**: 提供独立的前端Demo和后端测试脚本

### 🟡 潜在风险：复杂度增加

**关注点**: 本功能引入前后端分离、WebSocket、Redis等新技术栈，显著增加了项目复杂度。

**缓解措施**:
- 严格遵循渐进式学习路径，先实现最简单的MVP（单用户Web界面）
- 每个新技术引入时提供详细的学习笔记和示例代码
- 在`research.md`中记录技术选型的理由和最佳实践
- 确保每个阶段都有独立可运行的版本，避免"全盘失败"

### 🟢 总体评估: **PASS** - 可以进入Phase 0研究阶段

所有宪章原则均有对应的合规措施。需要特别关注的是保持代码注释的完整性（中文docstring）和TDD流程的严格执行，因为新技术栈可能让开发者倾向于"先实现再测试"。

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

本功能采用**前后端分离架构**，在现有项目根目录下新增`frontend/`目录，后端代码继续保留在`src/`中：

```text
# 后端部分（扩展现有src/结构）
src/
├── agent/              # [现有] Agent执行引擎（保持不变）
├── llm/                # [现有] LLM客户端（保持不变）
├── tools/              # [现有] 工具注册和实现（保持不变）
├── storage/            # [现有] JSON持久化（保持不变）
├── config/             # [现有] 配置管理（保持不变）
├── cli/                # [现有] CLI界面（保持不变）
└── web/                # [新增] Web服务层
    ├── __init__.py
    ├── app.py          # FastAPI应用入口
    ├── api/            # RESTful API端点
    │   ├── __init__.py
    │   ├── health.py       # 健康检查端点
    │   └── sessions.py     # 会话管理API（创建、查询、删除会话）
    ├── websocket/      # WebSocket处理
    │   ├── __init__.py
    │   ├── handler.py      # WebSocket连接处理器
    │   ├── manager.py      # 连接管理器（跟踪活跃连接）
    │   └── protocol.py     # 消息协议定义
    ├── session/        # 会话管理
    │   ├── __init__.py
    │   ├── redis_store.py  # Redis会话存储
    │   ├── session.py      # 会话实体和逻辑
    │   └── cache.py        # 缓存管理（天气等数据）
    ├── middleware/     # 中间件
    │   ├── __init__.py
    │   ├── cors.py         # CORS配置
    │   └── rate_limit.py   # 速率限制
    └── models/         # Web层数据模型（Pydantic）
        ├── __init__.py
        ├── message.py      # 消息模型
        └── session.py      # 会话模型

# 前端部分（新增）
frontend/
├── public/             # 静态资源
│   ├── index.html
│   └── favicon.ico
├── src/
│   ├── main.js         # 应用入口（Vue.js）或main.jsx（React）
│   ├── App.vue         # 根组件（Vue.js）或App.jsx（React）
│   ├── components/     # UI组件
│   │   ├── ChatBox.vue         # 聊天输入框
│   │   ├── MessageList.vue     # 消息列表
│   │   ├── MessageItem.vue     # 单条消息
│   │   ├── LoadingIndicator.vue # 加载指示器
│   │   └── ConnectionStatus.vue # 连接状态提示
│   ├── services/       # 业务逻辑
│   │   ├── websocket.js    # WebSocket客户端封装
│   │   └── api.js          # REST API调用
│   ├── store/          # 状态管理（Vuex或Redux）
│   │   └── chat.js         # 聊天状态管理
│   └── assets/         # 样式和图片
│       └── styles.css
├── tests/              # 前端测试
│   ├── unit/           # 组件单元测试
│   └── e2e/            # 端到端测试
├── package.json
├── vite.config.js      # 构建配置（Vite）
└── README.md

# 测试部分（扩展现有tests/结构）
tests/
├── unit/               # [现有] 单元测试
│   └── web/            # [新增] Web层单元测试
│       ├── test_api.py
│       ├── test_websocket.py
│       └── test_session.py
├── integration/        # [现有] 集成测试
│   └── web/            # [新增] Web集成测试
│       ├── test_full_flow.py   # 完整对话流程测试
│       └── test_redis.py       # Redis集成测试
└── contract/           # [新增] 契约测试
    ├── test_websocket_protocol.py  # WebSocket消息格式测试
    └── test_api_schema.py          # API响应格式测试

# 配置和部署（新增）
docker/
├── Dockerfile.backend      # 后端Docker镜像
├── Dockerfile.frontend     # 前端Docker镜像（生产构建）
└── docker-compose.yml      # 本地开发环境编排

nginx/
└── nginx.conf              # 负载均衡和反向代理配置

# 文档（扩展）
docs/
├── learning-notes/         # [现有] 学习笔记
│   └── 005-web-architecture.md  # [新增] 本功能学习总结
└── api/                    # [新增] API文档
    └── websocket-protocol.md    # WebSocket协议说明
```

**Structure Decision**:

选择**前后端分离架构**的原因：

1. **模块化清晰**: 前端和后端完全解耦，便于独立开发和测试
2. **技术栈隔离**: Python后端和JavaScript前端使用各自的工具链（pip vs npm）
3. **复用现有代码**: 后端代码在`src/`下扩展，不影响现有`src/agent/`和`src/tools/`模块
4. **未来扩展性**: 如果将来需要开发移动App，可以复用同一套后端API
5. **符合宪章**: 模块化架构原则（Principle IV），每个目录职责单一且可独立测试

**与现有项目的集成方式**:
- `src/web/`层调用现有的`AgentExecutor`（`src/agent/executor.py`）处理用户消息
- 复用现有的`ToolRegistry`（`src/tools/registry.py`）和已注册的工具（如天气查询）
- 会话历史可选择性复用`src/storage/json_storage.py`或完全迁移到Redis

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

本功能没有违反宪章的核心原则，但存在**合理的复杂度增加**，记录如下：

| 增加的复杂度 | 为什么需要 | 更简单的替代方案被拒绝的原因 |
|-----------|------------|-------------------------------------|
| 引入Redis | 支持多用户会话隔离和水平扩展 | 使用文件系统或内存存储无法在多个服务器实例间共享会话状态，无法实现负载均衡 |
| 前后端分离架构 | 实现现代Web应用的标准实践，前端可独立部署到CDN | 服务端渲染（如Flask模板）无法提供流畅的实时交互体验（流式输出、WebSocket双向通信） |
| WebSocket协议 | 实现实时双向通信和流式响应显示 | 使用HTTP轮询（polling）会产生大量无效请求，延迟高且浪费服务器资源 |
| 前端框架（React/Vue.js） | 提供响应式UI和组件化开发，提高代码可维护性 | 使用Vanilla JS编写复杂的状态管理和DOM操作会导致代码混乱且难以测试 |
| 异步编程（async/await） | FastAPI的性能依赖异步IO，支持高并发 | 同步代码（如Flask同步模式）会阻塞线程，无法达到500并发用户的目标 |

**复杂度合理性说明**:

所有引入的复杂度都是为了满足规格说明中的核心需求（多用户、高并发、实时交互），而非过度设计。遵循宪章的渐进式学习路径（Principle II），将在实现过程中逐步引入这些技术，每个阶段都有独立可运行的版本。
