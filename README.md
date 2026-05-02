# 🏫 乡村教师 AI Agent

> 面向乡村教师和学生的智能教学双端系统，基于 Self-RAG + LangGraph Agent 构建

## 📖 项目简介

乡村教师 AI Agent 是一套为资源匮乏地区设计的智能教学系统，包含**教师端**和**学生端**两个独立子系统。教师端帮助乡村教师高效备课、分析学情；学生端为学生提供个性化学习辅导和薄弱点专项练习。

**核心亮点**：

- 🧠 **Self-RAG 防幻觉**：生成后自动反思，评估回答是否被检索结果支持，必要时重新检索
- 🤖 **双端 Agent 工作流**：教师端和学生端各有独立的 LangGraph Agent，按意图路由到不同处理路径
- 📚 **多模态 RAG**：支持文本+图片混合检索，集成 OCR 和图片理解
- 💾 **三层记忆系统**：教师工作记忆 + 学生个性记忆 + 教学经验记忆
- 🐳 **一键部署**：Docker Compose 编排 5 个容器，开箱即用

## 🏗️ 系统架构

```
┌─────────────────┐    ┌─────────────────┐
│   教师端前端      │    │   学生端前端      │
│  Vue3 + Element  │    │  Vue3 移动端风格  │
│   localhost:3000 │    │   localhost:3001 │
└────────┬────────┘    └────────┬────────┘
         │                      │
┌────────▼────────┐    ┌───────▼─────────┐
│   教师端后端      │    │   学生端后端      │
│  FastAPI + Agent │    │  FastAPI + Agent │
│   localhost:8000 │    │   localhost:8001 │
└────────┬────────┘    └───────┬─────────┘
         │                     │
    ┌────▼─────────────────────▼────┐
    │       Qdrant 向量数据库        │
    │       SQLite 关系数据库        │
    │         localhost:6333        │
    └──────────────────────────────┘
```

## ✨ 功能展示

### 教师端

| 功能 | 说明 |
|------|------|
| 🗣️ 智能对话 | 基于 Self-RAG 的对话助手，自动检索教材知识库，减少幻觉 |
| 📝 教案生成 | 输入科目+年级+主题，一键生成含教学步骤、重难点、PPT大纲的完整教案 |
| 📊 学情分析 | AI 自动分析学生考试数据，定位薄弱知识点，给出改进建议 |
| 👥 学生管理 | 管理学生信息、查看薄弱科目 |
| 🔍 工具集 | Web 搜索、OCR 识别、图片理解、Tavily AI 搜索、Jina 网页阅读 |

### 学生端

| 功能 | 说明 |
|------|------|
| 💬 学习对话 | 与"学习小伙伴" AI 对话，用简单语言解答疑问 |
| 📈 学习中心 | 环形进度图展示掌握率，按科目列出薄弱知识点 |
| ✏️ 智能练习 | 根据薄弱点自动生成选择题，含答案和解析 |
| 📋 错题本 | 按知识点归类错题，AI 分析原因并推荐同类题 |
| 📅 个性化计划 | 基于学习风格和薄弱点生成周学习计划 |
| 👤 个人档案 | 查看和编辑学习风格、偏好，支持对话中自动更新 |

## 🧠 Agent 工作流

### 教师端 Agent

```
inject_memory → analyze_query → [条件路由]
                                  ├─ retrieve → retrieve_docs → generate_response
                                  ├─ tool → call_tool → generate_response
                                  └─ generate → generate_response
```

### 学生端 Agent

```
inject_memory → analyze_intent → [条件路由]
                                  ├─ rag → rag_retrieve → generate_response
                                  ├─ weak_points → query_weak_points → generate_response
                                  ├─ update_profile → update_profile → generate_response
                                  └─ generate → generate_response
```

### Self-RAG 反思机制

```
retrieve → generate → reflect → [评估4维度]
                              ├─ is_supported: 回答是否被上下文支持
                              ├─ is_relevant: 回答是否相关
                              ├─ needs_retrieval: 是否需要重新检索
                              └─ score: 质量评分(0-1)
                              → 若 needs_retrieval=True，扩大检索范围重新生成
```

## 🛠️ 技术栈

| 类别 | 技术 |
|------|------|
| 后端框架 | FastAPI + Uvicorn |
| Agent 框架 | LangGraph + LangChain |
| LLM 集成 | OpenAI GPT-4 / GPT-4-Vision |
| 向量数据库 | Qdrant |
| 关系数据库 | SQLAlchemy + aiosqlite |
| 前端框架 | Vue 3 + Vite |
| UI 组件 | Element Plus（教师端）/ 自定义移动端 UI（学生端） |
| 容器化 | Docker + Docker Compose |
| 反向代理 | Nginx |
| 测试 | pytest + vitest + @vue/test-utils |

## 📁 项目结构

```
rural-teacher-ai/
├── backend/                    # 教师端后端
│   ├── app/
│   │   ├── agent/              # LangGraph Agent 工作流
│   │   ├── api/routes/         # API 路由
│   │   ├── database/           # 数据库连接与模型
│   │   ├── memory/             # 三层记忆系统
│   │   ├── rag/                # Self-RAG + 多模态 RAG + Qdrant
│   │   ├── skills/             # 技能 (教案生成, 学情分析)
│   │   ├── tools/              # 工具 (OCR, 图片理解, Tavily, Jina)
│   │   ├── config.py
│   │   └── llm_client.py       # 统一 LLM 客户端管理
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── student-backend/            # 学生端后端
│   ├── app/
│   │   ├── agent/              # 学生 Agent (意图路由)
│   │   ├── api/routes/         # API 路由
│   │   ├── memory/             # 学生学习记忆
│   │   └── skills/             # 技能 (薄弱点专练, 个性化计划, 错题分析)
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── teacher-frontend/           # 教师端前端
│   ├── src/views/              # ChatView, LessonView, AnalysisView, StudentsView
│   ├── tests/
│   ├── Dockerfile
│   └── nginx.conf
├── student-frontend/           # 学生端前端
│   ├── src/views/              # LoginView, ChatView, LearningView, ProfileView
│   ├── tests/
│   ├── Dockerfile
│   └── nginx.conf
├── docker/
│   └── docker-compose.yml
├── .env.example
├── .gitignore
├── start.sh
└── start-docker.bat
```

## 🚀 快速开始

### 方式一：Docker 部署（推荐）

**前提条件**：安装 [Docker Desktop](https://www.docker.com/products/docker-desktop/)

```bash
# 1. 克隆仓库
git clone https://github.com/你的用户名/rural-teacher-ai.git
cd rural-teacher-ai

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 填入你的 API 密钥

# 3. 一键启动
docker compose -f docker/docker-compose.yml up -d --build
```

启动后访问：

| 服务 | 地址 |
|------|------|
| 教师端前端 | http://localhost:3000 |
| 学生端前端 | http://localhost:3001 |
| 教师端 API 文档 | http://localhost:8000/docs |
| 学生端 API 文档 | http://localhost:8001/docs |
| Qdrant 控制台 | http://localhost:6333/dashboard |

### 方式二：本地开发

**前提条件**：Python 3.11+、Node.js 20+、Qdrant

```bash
# 启动 Qdrant
docker run -d -p 6333:6333 qdrant/qdrant:latest

# 启动教师端后端
cd backend
pip install -r requirements.txt
uvicorn main:app --port 8000 --reload

# 启动学生端后端（新终端）
cd student-backend
pip install -r requirements.txt
uvicorn main:app --port 8001 --reload

# 启动教师端前端（新终端）
cd teacher-frontend
npm install
npm run dev

# 启动学生端前端（新终端）
cd student-frontend
npm install
npm run dev
```

## ⚙️ 环境变量

复制 `.env.example` 为 `.env`，必填项如下：

| 变量 | 说明 | 示例 |
|------|------|------|
| `OPENAI_API_KEY` | OpenAI API 密钥（必填） | sk-xxx |
| `OPENAI_API_BASE` | API 基础地址 | https://api.openai.com/v1 |
| `LLM_MODEL` | 默认语言模型 | gpt-4 |
| `MULTIMODAL_MODEL` | 多模态模型 | gpt-4-vision-preview |

可选配置：`MINIMAX_API_KEY`、`TAVILY_API_KEY`、`JINA_API_KEY` 等，详见 `.env.example`。

## 🧪 测试

```bash
# 教师端后端测试
cd backend && python -m pytest tests/ -v

# 学生端后端测试
cd student-backend && python -m pytest tests/ -v

# 教师端前端测试
cd teacher-frontend && npm test

# 学生端前端测试
cd student-frontend && npm test
```

当前测试覆盖：**194 项测试全部通过**（后端 101 + 前端 93）

## 📊 数据库设计

| 表名 | 说明 |
|------|------|
| students | 学生信息（姓名、年级、班级、特征、薄弱科目） |
| exams | 考试记录（科目、分数、错题） |
| knowledge_points | 知识点掌握度（0-1） |
| study_plans | 学习计划（内容、日期、状态） |
| student_memories | 学生个性记忆（学习风格、偏好、进步历史） |

## 📄 License

MIT License
