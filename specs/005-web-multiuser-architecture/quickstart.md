# Quick Start Guide: Web Multi-User Architecture

**Feature**: 005-web-multiuser-architecture  
**Created**: 2026-03-26  
**Purpose**: 快速启动本地开发环境并运行Web应用

---

## 前置条件

### 必需软件

| 软件 | 版本 | 用途 | 安装指南 |
|------|------|------|----------|
| Python | 3.9+ | 后端运行时 | https://www.python.org/downloads/ |
| Node.js | 16+ | 前端构建工具 | https://nodejs.org/ |
| Redis | 7.0+ | 会话存储和缓存 | https://redis.io/download/ |
| Git | 2.0+ | 版本控制 | https://git-scm.com/downloads |

### 环境变量

创建项目根目录下的`.env`文件：

```bash
# LLM API配置
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-3.5-turbo

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# 服务器配置
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
FRONTEND_PORT=5173

# 速率限制
RATE_LIMIT_PER_MINUTE=10

# WebSocket心跳
WEBSOCKET_HEARTBEAT_INTERVAL=30
```

---

## 安装步骤

### 1. 克隆代码并切换分支

```bash
git clone <repository_url>
cd agent_my
git checkout 005-web-multiuser-architecture
```

### 2. 安装后端依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

**requirements.txt新增内容**:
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
```

### 3. 安装前端依赖

```bash
cd frontend
npm install
```

**package.json内容**:
```json
{
  "name": "agent-web-frontend",
  "version": "1.0.0",
  "dependencies": {
    "vue": "^3.3.8",
    "element-plus": "^2.4.3"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^4.5.0",
    "vite": "^5.0.2",
    "vitest": "^1.0.1",
    "@vue/test-utils": "^2.4.1"
  },
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "test": "vitest"
  }
}
```

### 4. 启动Redis服务

```bash
# Windows (如果使用WSL或Redis for Windows):
redis-server

# macOS (使用Homebrew):
brew services start redis

# Linux:
sudo systemctl start redis
```

验证Redis运行：
```bash
redis-cli ping
# 应返回: PONG
```

---

## 启动服务

### 方式1: 手动启动（开发推荐）

#### 终端1：后端服务

```bash
# 在项目根目录
cd src/web
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

访问 http://localhost:8000/docs 查看自动生成的API文档（Swagger UI）

#### 终端2：前端开发服务器

```bash
# 在项目根目录
cd frontend
npm run dev
```

访问 http://localhost:5173 打开前端界面

---

### 方式2: Docker Compose（生产推荐）

```bash
docker-compose up --build
```

**docker-compose.yml内容**:
```yaml
version: '3.8'

services:
  redis:
    image: redis:7.0-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes

  backend:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    ports:
      - "8000:8000"
    environment:
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    env_file:
      - .env
    depends_on:
      - redis
    volumes:
      - ./src:/app/src
      - ./data:/app/data

  frontend:
    build:
      context: ./frontend
      dockerfile: ../docker/Dockerfile.frontend
    ports:
      - "5173:5173"
    volumes:
      - ./frontend/src:/app/src
    depends_on:
      - backend

volumes:
  redis_data:
```

---

## 验证安装

### 1. 测试后端健康检查

```bash
curl http://localhost:8000/health
```

**预期响应**:
```json
{
  "status": "ok",
  "timestamp": "2026-03-26T10:00:00Z"
}
```

### 2. 测试创建会话

```bash
curl -X POST http://localhost:8000/sessions \
  -H "Content-Type: application/json"
```

**预期响应**:
```json
{
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "created_at": "2026-03-26T10:00:00Z",
  "last_active_at": "2026-03-26T10:00:00Z",
  "message_count": 0
}
```

### 3. 测试WebSocket连接

使用浏览器控制台或Postman WebSocket工具：

```javascript
// 浏览器控制台
const sessionId = 'a1b2c3d4-e5f6-7890-abcd-ef1234567890';
const ws = new WebSocket(`ws://localhost:8000/ws/${sessionId}`);

ws.onopen = () => console.log('连接成功');
ws.onmessage = (event) => console.log('收到消息:', event.data);

// 发送测试消息
ws.send(JSON.stringify({
  type: 'user_message',
  payload: { content: '你好' }
}));
```

---

## 常见问题排查

### 问题1: Redis连接失败

**错误信息**: `redis.exceptions.ConnectionError: Error 10061 connecting to localhost:6379`

**解决方案**:
1. 确认Redis服务已启动：`redis-cli ping`
2. 检查`.env`文件中的`REDIS_HOST`和`REDIS_PORT`配置
3. 如果使用Docker，确保后端服务使用`redis`作为主机名（而非`localhost`）

---

### 问题2: 前端无法连接后端

**错误信息**: `WebSocket connection failed` 或 `CORS policy`

**解决方案**:
1. 确认后端已启动并监听正确端口
2. 检查前端代码中的WebSocket URL（`ws://localhost:8000/ws/{session_id}`）
3. 确保FastAPI配置了CORS中间件（在`src/web/app.py`中）：

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # 前端开发服务器
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

### 问题3: 依赖安装失败

**错误信息**: `pip install`或`npm install`失败

**解决方案**:
1. **Python**: 更新pip到最新版本：`python -m pip install --upgrade pip`
2. **Node.js**: 清除npm缓存：`npm cache clean --force`
3. **网络问题**: 使用国内镜像源：
   - Python: `pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt`
   - Node.js: `npm install --registry=https://registry.npmmirror.com`

---

## 开发工作流

### 1. 运行测试

```bash
# 后端测试
pytest tests/unit/web/ -v --cov=src/web

# 前端测试
cd frontend
npm run test
```

### 2. 代码格式化

```bash
# 后端（Black）
black src/web/

# 前端（ESLint + Prettier）
cd frontend
npm run lint
```

### 3. 查看日志

- **后端日志**: 终端输出（Uvicorn自动打印）
- **前端日志**: 浏览器开发者工具Console面板
- **Redis日志**: `redis-cli MONITOR`（实时监控Redis命令）

---

## 目录结构速查

```text
agent_my/
├── .env                    # 环境变量配置
├── requirements.txt        # Python依赖
├── src/
│   └── web/                # 后端代码
│       ├── app.py          # FastAPI入口
│       ├── api/            # REST API端点
│       ├── websocket/      # WebSocket处理
│       └── session/        # 会话管理
├── frontend/
│   ├── package.json        # Node.js依赖
│   ├── src/
│   │   ├── App.vue         # 主组件
│   │   ├── components/     # UI组件
│   │   └── services/       # WebSocket客户端
│   └── vite.config.js      # Vite配置
├── docker/
│   ├── Dockerfile.backend  # 后端镜像
│   └── Dockerfile.frontend # 前端镜像
└── docker-compose.yml      # 多容器编排
```

---

## 下一步

- [ ] 阅读[data-model.md](./data-model.md)了解数据结构设计
- [ ] 阅读[contracts/websocket.md](./contracts/websocket.md)了解WebSocket协议
- [ ] 阅读[contracts/api.yaml](./contracts/api.yaml)了解REST API规范
- [ ] 执行`/speckit.tasks`生成详细的实现任务清单

---

## 技术支持

如有问题，请查阅：
1. **FastAPI文档**: https://fastapi.tiangolo.com/zh/
2. **Vue 3文档**: https://cn.vuejs.org/
3. **Redis文档**: https://redis.io/docs/
4. **项目Issue跟踪**: [创建GitHub Issue]
