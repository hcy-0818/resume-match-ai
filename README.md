# 智能简历解析与岗位匹配系统（AI Agent）

基于 **Python + LangChain/LangGraph + Vue3** 的智能简历解析与岗位匹配系统：上传简历文件（PDF / Word / 图片），AI Agent 自动解析为结构化信息，并与岗位库做向量检索 + 智能匹配，输出匹配打分与分析报告。

## ✨ 功能特性

- **多格式简历解析**：文本型 PDF、Word 走文本模型；图片简历、扫描件 PDF 自动路由到视觉模型（qwen-vl）识别
- **AI Agent 工作流**：LangGraph 编排「解析」与「匹配」两条流水线，结构化输出（Pydantic）保证数据可靠
- **智能岗位匹配**：简历向量化 → Chroma 检索候选岗位 → LLM 逐岗分析，输出匹配度评分、满足/缺失要求、提升建议
- **岗位库管理**：内置示例岗位，支持手动录入与 JSON / CSV / XLSX 批量导入
- **隐私保护**：API Key 走 .env、简历原文不落日志、电话邮箱脱敏展示
- **异步任务**：解析/匹配后台执行，前端轮询状态，体验流畅

## 🏗️ 技术架构

| 层 | 技术 |
| --- | --- |
| 前端 | Vue3 + TypeScript + Vite + Element Plus + Pinia + Vue Router |
| 后端 | FastAPI + SQLAlchemy + SQLite |
| AI 编排 | LangChain + LangGraph（解析 Agent、匹配 Agent） |
| 大模型 | 阿里云百炼 Qwen：`qwen-max`（文本）、`qwen-vl-max`（视觉）、`text-embedding-v4`（向量化） |
| 向量库 | Chroma（本地持久化） |
| 文件解析 | PyMuPDF（PDF 文本提取 + 扫描件检测）、python-docx（Word） |

```mermaid
flowchart LR
  subgraph 前端
    UI[Vue3 + Element Plus]
  end
  subgraph 后端 FastAPI
    PARSER[文件解析<br/>PyMuPDF / python-docx]
    AGENT{LangGraph<br/>解析 Agent}
    TEXT[qwen-max]
    VISION[qwen-vl-max]
    SCHEMA[(结构化简历<br/>ResumeInfo)]
    EMBED[向量化<br/>text-embedding-v4]
    CHROMA[(Chroma 岗位库)]
    MATCH{匹配 Agent}
    REPORT[匹配报告<br/>评分/建议]
  end
  UI -->|上传 PDF/Word/图片| PARSER
  PARSER -->|文本| AGENT
  PARSER -->|图片/扫描件| AGENT
  AGENT -->|文本简历| TEXT
  AGENT -->|图像简历| VISION
  TEXT --> SCHEMA
  VISION --> SCHEMA
  SCHEMA --> EMBED --> CHROMA
  SCHEMA --> MATCH
  CHROMA -->|top-k 检索| MATCH
  MATCH -->|逐岗分析 qwen-max| REPORT
  REPORT --> UI
```

## 📁 目录结构

```
├── backend/
│   ├── app/
│   │   ├── agent/        # LangGraph 工作流 + Prompt 集中管理
│   │   ├── api/          # FastAPI 路由（简历 / 岗位）
│   │   ├── core/         # 配置、LLM/Embedding 工厂
│   │   ├── models/       # SQLAlchemy ORM（Resume / Job / MatchRecord）
│   │   ├── schemas/      # Pydantic 模型（结构化简历、匹配结果）
│   │   ├── services/     # 文件解析、简历/岗位/匹配服务
│   │   ├── seed/         # 内置示例岗位数据
│   │   ├── utils/        # 脱敏等工具
│   │   └── vectordb/     # Chroma 封装
│   └── tests/            # pytest（24 个用例，LLM 全部 mock）
└── frontend/
    └── src/
        ├── api/          # Axios 封装与接口层
        ├── components/   # MatchCard 等
        ├── stores/       # Pinia
        ├── types/        # 与后端 schema 对应的 TS 类型
        └── views/        # 简历库 / 简历详情 / 岗位管理
```

## 🚀 快速开始

### 1. 准备环境

- Python 3.11+（本项目在 3.13 验证）与 [uv](https://docs.astral.sh/uv/)
- Node.js 18+（本项目在 Node 24 验证）

### 2. 启动后端

```bash
cd backend
cp .env.example .env
# 编辑 .env，填入百炼 API Key（https://bailian.console.aliyun.com/ 申请）
uv venv --python <你的 python 路径>
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

首次启动会自动建表并导入 10 条内置示例岗位（含向量化）。

API 文档：http://localhost:8000/docs

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173 ，上传简历即可体验完整流程。

## 📋 岗位批量导入格式

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| title | ✅ | 岗位名称 |
| description | ✅ | 岗位职责 |
| company / department / location / requirements | 选填 | 公司 / 部门 / 地点 / 任职要求 |

- **JSON**：岗位对象数组，如 `[{"title": "...", "description": "..."}]`
- **CSV / XLSX**：首行为字段名（同上），每行一个岗位

## 🧪 测试

```bash
cd backend
uv run pytest
```

LLM 调用在测试中全部 mock，测试不依赖网络与真实 API。

## 📡 API 概览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/resumes/upload` | 上传简历（后台异步解析） |
| GET | `/api/resumes` | 简历列表 |
| GET | `/api/resumes/{id}` | 简历详情（结构化结果，PII 脱敏） |
| DELETE | `/api/resumes/{id}` | 删除简历及匹配记录 |
| POST | `/api/resumes/{id}/match` | 启动岗位匹配（后台异步） |
| GET | `/api/resumes/{id}/matches` | 匹配报告（按分数降序） |
| GET/POST | `/api/jobs` | 岗位列表 / 新建 |
| GET/PUT/DELETE | `/api/jobs/{id}` | 岗位详情 / 更新 / 删除 |
| POST | `/api/jobs/import` | 批量导入（JSON/CSV/XLSX） |

## 🔒 隐私说明

- 简历内容仅发送给已配置的百炼 API 用于解析与匹配，不做其他用途
- 简历原文不写入日志、不通过 API 返回
- 电话、邮箱在展示时自动脱敏
- 所有数据（SQLite / Chroma）存储在本地 `backend/data/` 目录（已 gitignore）
