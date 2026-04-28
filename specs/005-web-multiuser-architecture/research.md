# Research: Web Multi-User Architecture

**Feature**: 005-web-multiuser-architecture  
**Created**: 2026-03-26  
**Purpose**: 解决Technical Context中的所有NEEDS CLARIFICATION项，为实现提供技术决策依据

---

## 研究任务清单

根据`plan.md`的Technical Context，以下问题需要研究：

1. **前端框架选择**: React vs Vue.js vs 轻量级方案
2. **UI组件库**: 基于前端框架的选择
3. **是否引入关系数据库**: PostgreSQL/MySQL用于长期存储
4. **前端测试框架**: Jest/Vitest/其他
5. **单用户请求频率限制**: 具体数值（例如10次/分钟）
6. **WebSocket心跳间隔**: 具体数值（例如30秒）

---

## 1. 前端框架选择

### 决策: **Vue.js 3 + Composition API**

### 理由

1. **学习曲线平缓**: 
   - Vue.js的模板语法更接近HTML，对初学者友好
   - 符合宪章的"渐进式学习路径"（Principle II）
   - 官方中文文档完善，降低学习成本

2. **轻量级**: 
   - Vue 3核心库约34KB（gzip压缩后），比React+ReactDOM小约20%
   - 对于中小型项目，构建产物更小，加载速度更快

3. **内置功能丰富**: 
   - 响应式系统开箱即用（Reactivity API）
   - 不需要额外引入状态管理库就能处理中等复杂度的状态（Pinia作为可选项）
   - 内置过渡和动画支持

4. **适合项目规模**: 
   - 本项目前端规模预计1500行左右，属于中小型应用
   - Vue的"渐进式"特性允许从简单开始，需要时再引入复杂功能（如Pinia、Vue Router）

5. **与Python生态兼容**: 
   - FastAPI官方示例中使用Vue.js
   - 社区有成熟的FastAPI + Vue.js全栈实践

### 考虑过的替代方案

| 方案 | 优点 | 拒绝原因 |
|------|------|----------|
| React | 生态最丰富，就业市场需求大 | 学习曲线陡峭（JSX、Hooks、虚拟DOM概念），对学习项目过重 |
| Vanilla JS + WebSocket | 零依赖，最轻量 | 需要手动实现响应式、组件化、状态管理，代码量和复杂度激增 |
| Svelte | 编译时优化，性能极佳 | 生态较新，学习资源少，不利于长期维护和学习 |

### 最佳实践

- 使用Composition API（而非Options API），贴近React Hooks思想，便于后续学习迁移
- 使用Vite作为构建工具（Vue 3官方推荐，启动速度快）
- 使用`<script setup>`语法糖，减少样板代码

---

## 2. UI组件库选择

### 决策: **Element Plus**

### 理由

1. **Vue 3原生支持**: 
   - Element Plus是Element UI的Vue 3版本，专为Composition API设计
   - 组件完整，涵盖聊天应用所需的所有UI元素（Input、Button、Message、Loading等）

2. **中文优先**: 
   - 官方中文文档，组件命名和示例都有中文
   - 符合宪章的"代码可读性优先"（中文注释）

3. **开箱即用**: 
   - 提供现成的主题系统和响应式布局组件
   - 不需要从零设计UI，加速开发

4. **社区活跃**: 
   - GitHub 20k+ stars，维护积极
   - 大量中文社区资源和问题解答

### 考虑过的替代方案

| 方案 | 优点 | 拒绝原因 |
|------|------|----------|
| Ant Design Vue | 设计规范严谨，企业级 | 组件过于复杂，学习成本高，对聊天应用是过度设计 |
| Naive UI | 轻量级，TypeScript原生 | 文档和社区资源相对较少 |
| 手写UI | 完全自定义，学习CSS | 时间成本高，与本功能的核心目标（Web化Agent）无关 |

### 最佳实践

- 按需引入组件（减少打包体积）
- 使用Element Plus的Message组件实现消息气泡
- 使用Loading组件显示"正在思考..."状态

---

## 3. 是否引入关系数据库

### 决策: **初期不引入，使用Redis + 文件系统**

### 理由

1. **复杂度控制**: 
   - 引入PostgreSQL/MySQL会增加部署复杂度（额外的服务、迁移脚本、ORM学习）
   - 违反"渐进式学习路径"原则，应先实现基本功能

2. **当前需求可满足**: 
   - Redis可存储会话数据（Hash结构）和缓存（String/Set）
   - 对话历史可继续使用现有的`src/storage/json_storage.py`（文件系统持久化）
   - 24小时会话过期机制用Redis的TTL即可实现

3. **性能足够**: 
   - Redis读写性能远超关系数据库，满足100-500并发目标
   - 对话历史的查询场景简单（按会话ID读取），不需要SQL的复杂查询能力

4. **可扩展性**: 
   - 后续如果需要用户账号系统、数据分析等功能，可在Phase 2引入数据库
   - 数据模型已在`data-model.md`中定义，未来迁移成本可控

### 何时需要引入数据库

- 用户注册/登录系统（需要持久化账号信息）
- 长期对话历史归档（超过24小时）
- 复杂查询需求（如"查询所有提到天气的对话"）
- 用户行为分析和统计

### 最佳实践

- Redis数据结构设计：
  - `session:{session_id}` (Hash) 存储会话元数据
  - `messages:{session_id}` (List) 存储消息历史（最近100条）
  - `cache:weather:{city}` (String) 缓存天气查询结果
- 设置合理的TTL（会话24小时，天气缓存1小时）

---

## 4. 前端测试框架

### 决策: **Vitest + Vue Test Utils + Playwright**

### 理由

1. **Vitest**: 单元测试和组件测试
   - Vite原生支持，配置简单（几乎零配置）
   - 与Vite共享配置，启动速度极快
   - 兼容Jest API，降低学习成本

2. **Vue Test Utils**: Vue组件专用测试工具
   - Vue官方维护，与Vue 3完美集成
   - 支持mount、shallowMount等工具，便于测试组件

3. **Playwright**: 端到端测试
   - 支持Chrome、Firefox、Safari跨浏览器测试
   - 比Cypress更快，支持并行测试
   - Microsoft维护，更新积极

### 测试策略

- **单元测试（Vitest）**: 
  - 测试`services/websocket.js`的连接、重连逻辑
  - 测试`store/chat.js`的状态管理

- **组件测试（Vitest + Vue Test Utils）**: 
  - 测试`ChatBox.vue`的输入验证和事件触发
  - 测试`MessageList.vue`的消息渲染

- **E2E测试（Playwright）**: 
  - 模拟用户完整流程：打开页面 → 发送消息 → 收到回复 → 刷新页面保留历史

### 目标覆盖率

- 单元测试覆盖率: ≥ 80%
- 组件测试覆盖率: ≥ 70%（UI组件允许更低）
- E2E测试: 至少覆盖P1和P2的核心用户故事

---

## 5. 单用户请求频率限制

### 决策: **10次/分钟**

### 理由

1. **正常使用分析**: 
   - 用户平均阅读一条智能体回复需要10-30秒
   - 正常对话节奏约2-4次/分钟
   - 10次/分钟留有足够余量（快速连续提问场景）

2. **防滥用**: 
   - 防止恶意用户通过脚本快速发送大量请求耗尽LLM API配额
   - 防止单用户占用过多服务器资源影响其他用户

3. **业界实践**: 
   - ChatGPT免费用户: 约3-5次/分钟（GPT-3.5）
   - Claude: 约5次/分钟（免费tier）
   - 我们设定的10次/分钟比主流产品更宽松，用户体验友好

### 实现方案

- 使用Redis的滑动窗口算法：
  ```python
  # 伪代码
  key = f"rate_limit:{session_id}"
  count = redis.incr(key)
  if count == 1:
      redis.expire(key, 60)  # 60秒过期
  if count > 10:
      raise RateLimitExceeded("每分钟最多10次请求")
  ```

- 超过限制时返回HTTP 429状态码，前端显示友好提示："请求过快，请稍后再试"

### 可调整性

- 在`src/config/settings.py`中配置：
  ```python
  RATE_LIMIT_PER_MINUTE = 10  # 可根据实际情况调整
  ```

---

## 6. WebSocket心跳间隔

### 决策: **30秒**

### 理由

1. **保持连接活跃**: 
   - 很多代理服务器和负载均衡器会在60-120秒无数据传输时关闭空闲连接
   - 30秒心跳确保连接不会被提前关闭

2. **资源效率**: 
   - 心跳消息体积小（<100字节），30秒间隔不会造成明显带宽浪费
   - 相比15秒心跳，减少一半的消息数量

3. **业界标准**: 
   - Socket.IO默认: 25秒
   - SignalR默认: 30秒
   - AWS API Gateway WebSocket: 建议<10分钟即可

### 实现方案

**后端**（FastAPI）:
```python
# 伪代码
async def websocket_heartbeat(websocket):
    while True:
        await asyncio.sleep(30)
        await websocket.send_json({"type": "ping"})
```

**前端**（Vue.js）:
```javascript
// 伪代码
setInterval(() => {
  if (ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({ type: 'pong' }));
  }
}, 30000);
```

### 超时检测

- 如果90秒（3个心跳周期）内未收到心跳响应，则认为连接断开
- 前端自动触发重连机制

---

## 技术栈最终清单

### 后端

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.9+ | 编程语言 |
| FastAPI | 0.104+ | Web框架 |
| Uvicorn | 0.24+ | ASGI服务器 |
| Redis | 7.0+ | 会话存储和缓存 |
| redis-py | 5.0+ | Redis Python客户端 |
| httpx | 0.25+ | 异步HTTP客户端 |
| pytest | 7.4+ | 测试框架 |
| pytest-asyncio | 0.21+ | 异步测试支持 |
| pytest-cov | 4.1+ | 测试覆盖率 |

### 前端

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue.js | 3.3+ | 前端框架 |
| Element Plus | 2.4+ | UI组件库 |
| Vite | 5.0+ | 构建工具 |
| Pinia | 2.1+ | 状态管理（如需要） |
| Vitest | 1.0+ | 单元测试 |
| Vue Test Utils | 2.4+ | 组件测试 |
| Playwright | 1.40+ | E2E测试 |

### 部署

| 技术 | 版本 | 用途 |
|------|------|------|
| Docker | 24.0+ | 容器化 |
| Docker Compose | 2.20+ | 多容器编排 |
| Nginx | 1.24+ | 反向代理和负载均衡 |

---

## 依赖安装清单

### 后端 (requirements.txt 新增)

```text
# Web服务
fastapi==0.104.1
uvicorn[standard]==0.24.0
websockets==12.0

# Redis
redis==5.0.1

# 异步HTTP
httpx==0.25.1

# 测试（开发依赖）
pytest-asyncio==0.21.1
httpx-test==0.23.0  # 用于测试FastAPI
```

### 前端 (package.json)

```json
{
  "dependencies": {
    "vue": "^3.3.8",
    "element-plus": "^2.4.3"
  },
  "devDependencies": {
    "vite": "^5.0.2",
    "vitest": "^1.0.1",
    "@vue/test-utils": "^2.4.1",
    "@playwright/test": "^1.40.0"
  }
}
```

---

## 学习资源

为符合宪章的"知识文档化"原则，记录关键学习资源：

### FastAPI + WebSocket
- 官方文档: https://fastapi.tiangolo.com/advanced/websockets/
- 中文教程: https://fastapi.tiangolo.com/zh/

### Vue 3 + Composition API
- 官方文档: https://cn.vuejs.org/guide/introduction.html
- Composition API: https://cn.vuejs.org/guide/extras/composition-api-faq.html

### Redis设计模式
- Redis官方文档: https://redis.io/docs/
- 会话管理模式: https://redis.io/docs/manual/patterns/distributed-locks/

### WebSocket最佳实践
- MDN WebSocket API: https://developer.mozilla.org/zh-CN/docs/Web/API/WebSocket
- 心跳机制: https://stackoverflow.com/questions/10585355/websocket-heartbeat

---

## 下一步行动

所有NEEDS CLARIFICATION已解决，可以进入Phase 1: Design & Contracts

- [x] Phase 0完成：所有技术选型已确定
- [ ] Phase 1待办：生成`data-model.md`（实体设计）
- [ ] Phase 1待办：生成`contracts/`（API和WebSocket协议定义）
- [ ] Phase 1待办：生成`quickstart.md`（启动指南）
