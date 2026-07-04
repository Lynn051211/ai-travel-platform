# ☁️ 云游 v2.1

基于 AI 大模型的全栈智能旅行平台，融合 RAG 知识库问答、AI 行程规划、天气查询、美食推荐等功能。

## 🏗️ 系统架构

```mermaid
graph TB
    subgraph 用户
        U[👤 浏览器 / 手机]
    end

    subgraph 前端[Vue 3 + TypeScript - 端口 4021]
        V[Element Plus UI]
        V --> |Nginx| API
    end

    subgraph 后端[FastAPI - 端口 8001]
        RT[路由层 routers/]
        AI[AI 引擎 ai/]
        MD[模型层 models/]
        MW[中间件 JWT]

        RT --> AI --> DeepSeek
        RT --> MD
        RT --> MW
    end

    subgraph 数据
        PG[(PostgreSQL :5433)]
        RD[(Redis :6379 内部)]
    end

    subgraph 外部
        LLM[DeepSeek API]
        WX[和风天气 API]
    end

    U --> V
    API --> PG
    API --> RD
    AI --> LLM
    AI --> WX

    style U fill:#0052d9,color:#fff
    style V fill:#e6f4ff,color:#0052d9
    style RT fill:#f0f5ff,color:#0052d9
    style PG fill:#52c41a,color:#fff
    style RD fill:#faad14,color:#fff
```

```mermaid
flowchart LR
    Q[用户提问] --> CHK{类型判断}
    CHK -->|旅行问题| RAG[RAG 检索<br/>知识库文档]
    CHK -->|天气查询| WAPI[和风天气 API]
    CHK -->|行程规划| PLAN[AI 行程规划师]
    RAG --> LLM[DeepSeek 生成回答]
    WAPI --> LLM
    PLAN --> LLM
    LLM --> STREAM[SSE 流式输出]
```

## 🚀 一键部署

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 填入 API Key

# 2. 启动
bash start.sh     # Linux/Mac
# 或
docker compose up -d  # Windows

# 3. 访问
# 前端：http://localhost:4021
# API 文档：http://localhost:8001/docs
# 默认账号：admin123 / admin123
```

## 📋 前置要求

- Docker & Docker Compose v2+
- 至少 4GB 可用内存
- 端口 4021, 8001, 5433 未被占用

## 🔧 端口说明

| 服务 | 技术 | 端口 |
|------|------|------|
| 前端 | Vue 3 + TypeScript + Vite | 4021 |
| 后端 | FastAPI + Uvicorn | 8001 |
| 数据库 | PostgreSQL 16 | 5433 |
| 缓存 | Redis 7 | 6379（内部） |

## 🎨 功能特性

### AI 旅行助手
- ✅ SSE 流式对话 + 多轮记忆
- ✅ RAG 知识库问答（基于旅游攻略文档）
- ✅ AI 行程规划（根据预算/偏好/天数）
- ✅ 实时天气查询（和风天气 API 集成）
- ✅ 智能美食推荐 + 预算估算
- ✅ Markdown 渲染 + 代码高亮

### 旅行管理
- ✅ 城市景点浏览 + 详情页（图文）
- ✅ 美食推荐 + 餐厅信息
- ✅ 行程日历 + 预算计算器
- ✅ 旅行笔记（富文本编辑 + 图片上传）
- ✅ 个人收藏 + 游记分享
- ✅ 紧急信息查询（使馆/医院/报警）

### 用户系统
- ✅ JWT 登录/注册（用户名 + 手机号）
- ✅ 图形验证码 + 短信验证码
- ✅ 手机号运营商级正则校验
- ✅ 个人设置（头像/昵称/手机号/密码修改）
- ✅ 头像上传 + 裁切缩放旋转
- ✅ 账号注销（冷静期机制）

### Admin 后台
- ✅ 仪表盘（用户/内容/游记统计）
- ✅ 用户管理 + 数据脱敏
- ✅ 内容审核管理
- ✅ 知识库文档上传

### 界面
- ✅ 暗黑模式切换（localStorage 持久化）
- ✅ 响应式布局（PC/平板/手机）
- ✅ 骨架屏加载 + 过渡动画
- ✅ Emoji 表情选择器

## 🗂️ 项目结构

```
travel_system/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── database.py           # 数据库配置
│   ├── utils.py              # 工具函数
│   ├── routers/              # 路由层
│   │   ├── auth.py           # 认证（JWT）
│   │   ├── ai_tools.py       # AI 工具（RAG/行程/天气）
│   │   ├── cities.py         # 城市/景点
│   │   ├── content.py        # 内容管理
│   │   ├── profile.py        # 个人设置
│   │   └── stickers.py       # 表情管理
│   ├── models/               # 数据模型
│   │   ├── user.py
│   │   ├── city.py
│   │   ├── attraction.py
│   │   ├── restaurant.py
│   │   ├── travel_note.py
│   │   ├── favorite.py
│   │   └── knowledge_doc.py  # RAG 知识库
│   ├── ai/                   # AI 引擎
│   │   ├── agent.py          # 旅行智能体
│   │   └── rag.py            # RAG 检索
│   └── schemas/              # Pydantic 模型
├── frontend/
│   ├── src/views/            # 14 个页面
│   │   ├── Home.vue          # 首页
│   │   ├── Chat.vue          # AI 对话
│   │   ├── Cities.vue        # 城市列表
│   │   ├── Food.vue          # 美食推荐
│   │   ├── Budget.vue        # 预算计算
│   │   ├── Calendar.vue      # 行程日历
│   │   ├── Favorites.vue     # 收藏
│   │   ├── Attractions.vue   # 景点浏览
│   │   ├── Emergency.vue     # 紧急信息
│   │   ├── TravelNote.vue    # 旅行笔记
│   │   ├── Login.vue         # 登录
│   │   ├── Register.vue      # 注册
│   │   ├── Settings.vue      # 个人设置
│   │   └── Admin.vue         # 管理后台
│   └── src/components/       # 通用组件
├── travel_guides/            # RAG 知识库文档
├── docker-compose.yml
└── .env.example
```

## 🔐 安全

- ✅ JWT access + refresh token
- ✅ 密码 bcrypt 哈希
- ✅ 手机号运营商级正则（移动/联通/电信/广电）
- ✅ 登录失败锁定 + 验证码
- ✅ 头像上传格式/大小校验
- ✅ 敏感数据脱敏
- ✅ API Key 通过环境变量注入，不硬编码

## 🤖 模型配置

AI 功能兼容 **所有 OpenAI 接口格式** 的大模型（DeepSeek / Kimi / 通义千问 / GPT / Claude 等），无需选择供应商，只需要 API Key。

### 配置步骤

1. 复制 `.env.example` → `.env`
2. 编辑 `.env`：
   ```
   DEEPSEEK_API_KEY=sk-你的Key
   QWEATHER_API_KEY=你的和风天气Key
   ```
3. 如需更换模型供应商，修改 `backend/ai/agent.py` 中的 `base_url` 即可（默认为 DeepSeek）
4. 重启服务：`docker compose restart backend`

### 已支持的 14 家模型提供商 URL

| 提供商 | API Base URL |
|--------|-------------|
| DeepSeek | `https://api.deepseek.com/v1` |
| OpenAI GPT | `https://api.openai.com/v1` |
| Anthropic Claude | `https://api.anthropic.com/v1` |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` |
| 通义千问 (阿里云) | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| 字节豆包 (火山) | `https://ark.cn-beijing.volces.com/api/v3` |
| Kimi (月之暗面) | `https://api.moonshot.cn/v1` |
| 智谱 GLM | `https://open.bigmodel.cn/api/paas/v4` |
| 百度文心 (千帆) | `https://qianfan.baidubce.com/v2` |
| 零一万物 Yi | `https://api.lingyiwanwu.com/v1` |
| 阶跃星辰 Step | `https://api.stepfun.com/v1` |
| MiniMax | `https://api.minimax.chat/v1` |
| 自定义 | 任意 OpenAI 兼容 URL |

## 📸 截图

见 `screenshots/` 目录。

## 📄 许可证

MIT License
