# CLAUDE.md

本文件是 Claude Code 在本仓库工作的约束规范。

## 项目概述

智能简历解析与岗位匹配系统（AI Agent）：上传简历文件（PDF/Word/图片）→ Agent 解析为结构化信息 → 向量检索岗位库 → 输出匹配打分与分析报告（匹配技能、缺失技能、提升建议）。

本项目定位为**写进简历的项目**：架构分层清晰、代码规范、有测试与 README、功能可演示是硬性要求。

## 技术栈（锁定，不得随意更换）

| 层 | 选型 |
| --- | --- |
| 后端 | Python 3.11+ / FastAPI / LangChain + LangGraph / SQLAlchemy / SQLite / Chroma |
| LLM | 阿里云百炼 DashScope：`qwen-max`（文本解析与匹配）、`qwen-vl-max`（图片/扫描件视觉识别）、`text-embedding-v4`（向量化）。模型 ID 以 .env 配置为准，以百炼控制台实际可用名称为准 |
| 前端 | Vue3 + TypeScript + Vite + Element Plus + Pinia + Vue Router + Axios |
| 文件解析 | PyMuPDF（PDF 文本提取 + 扫描件检测）、python-docx（Word）、图片直接走 qwen-vl-max |
| 工具链 | uv（后端依赖管理）、pnpm（前端）、pytest、Alembic |

## 目录结构

```
backend/
  app/
    api/        # FastAPI 路由（薄层，只做参数校验与响应）
    agent/      # LangGraph 工作流：解析 agent、匹配 agent、prompt 模板
    core/       # 配置(pydantic-settings)、LLM/Embedding 工厂
    models/     # SQLAlchemy ORM
    schemas/    # Pydantic 模型：结构化简历 ResumeInfo、匹配结果 MatchResult
    services/   # 业务逻辑：文件解析、岗位管理、匹配编排
    vectordb/   # Chroma 封装
  tests/
frontend/
  src/{api,views,components,stores,types,router}
data/           # SQLite + Chroma 持久化数据，git 忽略
```

分层依赖方向：api → services → models/vectordb；agent 只被 services 调用；core 被所有层引用。禁止反向依赖。

## AI Agent 设计约束

- 解析工作流（LangGraph）：按文件类型路由——文本 PDF/Word → qwen-max；扫描 PDF/图片 → qwen-vl-max；输出结构化简历 → 落库
- 匹配工作流（LangGraph）：简历向量化 → Chroma 检索 top-k 岗位 → qwen-max 逐岗分析 → 按匹配度排序输出
- 硬性规则：
  - 结构化输出必须用 Pydantic schema + `with_structured_output`，**禁止正则/字符串解析 LLM 输出**
  - LLM/Embedding 实例只能在 core/ 工厂中创建，业务代码不得直接实例化
  - Prompt 集中在 agent/prompts/ 管理，不得散落在业务代码中

## 编码规范

- Python：类型注解全覆盖；ruff 格式化与 lint；依赖注入避免循环引用；错误处理不吞异常
- Vue/TS：Composition API + `<script setup lang="ts">`；ESLint + Prettier；状态进 Pinia；Axios 统一封装（拦截器处理错误与 token）
- 通用：代码注释与 git 提交信息用英文；文档与 UI 文案用中文

## 安全与隐私（简历含个人敏感信息）

- API key 只从 .env 读取（pydantic-settings），.env 与 data/ 均不入库；代码中禁止硬编码任何密钥
- 上传白名单：PDF/DOCX/PNG/JPG，大小限制 10MB；文件名与内容做类型校验
- 简历原文与解析结果禁止写入日志；电话/邮箱等敏感字段支持脱敏展示
- 简历数据仅发送给已配置的百炼 API 解析，不得发往其他第三方服务

## 数据与配置

- SQLite：data/app.db；Chroma：data/chroma/；schema 变更必须新增 Alembic 迁移脚本
- 所有环境变量在 backend/.env.example 中声明并注释；README 说明获取方式

## 测试

- pytest 必测：解析 schema 校验、匹配排序逻辑、API 集成测试（TestClient）
- LLM 调用在测试中 mock，测试不依赖真实 API 与网络
- 前端 vitest 可选，优先级低于后端测试

## 开发命令

```bash
# 后端
cd backend && uv sync
uv run uvicorn app.main:app --reload
uv run pytest

# 前端（本机 pnpm 存在 esbuild EPERM 问题，统一使用 npm）
cd frontend && npm install
npm run dev
npm run build
```

## 协作规则

- 遵守用户全局 CLAUDE.md：中文回复、不自动 commit/push、红线操作（删除文件、改 .env/密钥、push 等）先询问
- 后端接口改动必须同步更新 frontend/src/types 与 frontend/src/api 封装
- 涉及 LLM 的改动（换模型、改 prompt、改调用方式）需说明模型选择与成本影响
- 新依赖必须写明用途，避免引入不必要的包
