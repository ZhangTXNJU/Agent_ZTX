# AI Agent Web应用 - 快速启动指南

## 🎉 已实现功能

### ✅ 后端 (FastAPI)
- REST API: 会话管理（创建、查询、删除）
- WebSocket: 实时对话通信
- Agent集成: 复用现有的AgentExecutor和工具系统
- 内存存储: MVP版本使用内存存储（未来可升级Redis）

### ✅ 前端 (Vue.js 3)
- 豆包风格界面: 现代化、美观的对话界面
- 实时通信: WebSocket双向通信
- 响应式设计: 支持桌面和移动设备
- 自动重连: 网络断开自动重连
- 建议问题: 快速开始对话

## 🚀 快速启动

### 1. 安装后端依赖

```bash
# 确保你在项目根目录
cd c:\Users\zhangtianxiang02\Desktop\agent_my

# 安装Python依赖（如果还没安装）
pip install -r requirements.txt
```

### 2. 安装前端依赖

```bash
# 进入前端目录
cd frontend

# 安装Node.js依赖
npm install

# 返回项目根目录
cd ..
```

### 3. 启动后端服务

```bash
# 在项目根目录，启动FastAPI服务器
python src/web/app.py
```

你应该看到：
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 4. 启动前端服务（新终端）

```bash
# 在新的终端窗口，进入前端目录
cd frontend

# 启动Vite开发服务器
npm run dev
```

你应该看到：
```
VITE v5.0.2  ready in XXX ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

### 5. 打开浏览器

访问: **http://localhost:5173/**

你将看到豆包风格的对话界面！🎉

## 📸 界面预览

```
┌─────────────────────────────────────────┐
│  🤖 AI Agent 智能助手      ● 已连接    │
├─────────────────────────────────────────┤
│                                         │
│            👋                           │
│     你好！我是AI智能助手                │
│   我可以帮你回答问题、查询天气等        │
│                                         │
│  [北京的天气怎么样？] [上海今天天气如何？] │
│                                         │
├─────────────────────────────────────────┤
│  输入你的问题... (按Enter发送)     [➤] │
│  支持查询全国52个城市的天气信息         │
└─────────────────────────────────────────┘
```

## 💬 使用示例

1. **查询天气**:
   - 输入: "北京的天气怎么样？"
   - 智能体会调用天气工具并返回实时数据

2. **多轮对话**:
   - 输入: "上海今天天气如何？"
   - 继续输入: "那明天呢？"
   - Agent会记住上下文

3. **点击建议**:
   - 点击欢迎界面上的建议问题快速开始

## 🔧 技术栈

### 后端
- **FastAPI**: Web框架
- **Uvicorn**: ASGI服务器
- **WebSocket**: 实时通信
- **Pydantic**: 数据验证

### 前端
- **Vue.js 3**: 前端框架（Composition API）
- **Vite**: 构建工具
- **原生WebSocket**: 实时通信
- **CSS变量**: 主题系统

## 📁 项目结构

```
agent_my/
├── src/
│   ├── agent/              # Agent执行引擎（复用）
│   ├── llm/                # LLM客户端（复用）
│   ├── tools/              # 工具系统（复用）
│   └── web/                # ✨ 新增：Web服务层
│       ├── app.py          # FastAPI应用入口
│       ├── models/         # Pydantic模型
│       └── session/        # 会话管理
│
├── frontend/               # ✨ 新增：Vue.js前端
│   ├── src/
│   │   ├── App.vue         # 主应用组件
│   │   ├── components/     # UI组件
│   │   │   └── MessageItem.vue
│   │   ├── services/       # 业务逻辑
│   │   │   └── websocket.js
│   │   └── assets/         # 样式
│   │       └── style.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
└── requirements.txt        # 已更新：添加FastAPI依赖
```

## 🎯 下一步计划

### P2阶段（多用户优化）
- [ ] 引入Redis替代内存存储
- [ ] 添加速率限制（10次/分钟）
- [ ] WebSocket心跳机制（30秒）
- [ ] 会话自动过期（24小时）

### P3阶段（高并发）
- [ ] 负载均衡配置（Nginx）
- [ ] 多实例部署支持
- [ ] 性能监控和日志

### UI增强
- [ ] Markdown渲染支持
- [ ] 代码高亮
- [ ] 图片显示
- [ ] 流式输出（逐字显示）

## ❓ 常见问题

### Q1: 后端启动失败？
**A**: 检查是否安装了所有依赖：
```bash
pip install fastapi uvicorn websockets
```

### Q2: 前端连接不上后端？
**A**: 确保：
1. 后端服务在 http://localhost:8000 运行
2. 检查浏览器Console是否有CORS错误
3. 确认防火墙未阻止端口

### Q3: WebSocket断开连接？
**A**: 系统会自动尝试重连（最多5次），如果失败请刷新页面

## 🎊 祝贺！

你已经成功运行了Web版的AI Agent！现在你可以：
- 通过浏览器与智能体对话
- 查询52个城市的天气
- 分享链接给其他人使用

享受你的智能助手吧！🚀
