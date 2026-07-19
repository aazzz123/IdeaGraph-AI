# IdeaGraph AI

基于 `IdeaGraph_AI_开发设计文档` 实现的 MVP 系统，当前包含：

- FastAPI 后端接口
- LangGraph 风格工作流节点
- SQLite 存储
- SSE 进度流
- DOCX 提案导出
- Next.js 前端演示页面
- 统一 LLM 配置与按 Agent 覆盖配置

## 项目结构

```text
backend/
  app/
    api/
    core/
    repositories/
    schemas/
    services/
    workflow/
frontend/
  app/
  components/
  hooks/
  lib/
  types/
```

## 本地运行

后端：

1. 进入 `backend`
2. 安装依赖：`pip install -r requirements.txt`
3. 启动服务：`uvicorn app.main:app --reload`
#  修改前端端口后要同步修改后端可访问： set ALLOWED_ORIGINS=http://localhost:3001 
# uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

前端：

1. 进入 `frontend`
2. 安装依赖：`npm install`
3. 如需修改接口地址，复制 `.env.example` 为 `.env.local`
4. 启动服务：`npm run dev`

默认前端地址为 `http://localhost:3000`，默认后端接口前缀为 `http://localhost:8000/api/v1`。

## 模型配置

配置入口：

- [backend/app/core/config.py]
- [backend/.env.example]
- [backend/app/services/llm_client.py]
- [backend/app/services/prompt_service.py]

统一配置示例：

```env
LLM_MODE=mock
LLM_PROVIDER=openai_compatible
LLM_MODEL=gpt-4.1-mini
LLM_API_KEY=
LLM_BASE_URL=https://api.openai.com/v1
LLM_TIMEOUT_SECONDS=90
LLM_MAX_RETRIES=2
LLM_TEMPERATURE=0.3
LLM_MAX_TOKENS=4000
LLM_STRUCTURED_OUTPUT_STRATEGY=auto
```

说明：

- `LLM_MODE=mock`：不真实调用模型，适合先联调前后端
- `LLM_MODE=live`：真实调用模型
- `LLM_PROVIDER=openai_compatible`：标准 OpenAI 兼容接口
- `LLM_PROVIDER=oneapi`：显式 OneAPI 模式，客户端会更倾向于走兼容性更高的 JSON 文本回退策略

OneAPI 示例：

```env
LLM_MODE=live
LLM_PROVIDER=oneapi
LLM_MODEL=qwen-max
LLM_API_KEY=sk-your-oneapi-key
LLM_BASE_URL=http://your-oneapi-host/v1
LLM_STRUCTURED_OUTPUT_STRATEGY=auto
```

## Agent 模型覆盖

当前支持为以下工作流节点单独覆盖模型配置：

- `prepare_context`
- `extract_evidence`
- `discover_opportunities`
- `rank_opportunities`
- `generate_concepts`
- `simulate_users`
- `run_red_team`
- `assess_feasibility`
- `aggregate_evaluations`
- `revise_concepts`
- `select_final_concept`
- `generate_proposal`

可覆盖项：

- `*_LLM_PROVIDER`
- `*_LLM_MODEL`
- `*_LLM_API_KEY`
- `*_LLM_BASE_URL`
- `*_LLM_TIMEOUT_SECONDS`
- `*_LLM_MAX_RETRIES`
- `*_LLM_TEMPERATURE`
- `*_LLM_MAX_TOKENS`
- `*_ENABLED`

示例：

```env
DISCOVER_OPPORTUNITIES_LLM_MODEL=gpt-4.1
GENERATE_CONCEPTS_LLM_MODEL=gpt-4.1
SIMULATE_USERS_LLM_MODEL=gpt-4.1-mini
RUN_RED_TEAM_LLM_MODEL=qwen-max
ASSESS_FEASIBILITY_LLM_MODEL=qwen-plus
GENERATE_PROPOSAL_LLM_MODEL=gpt-4.1-mini
```

## 当前工作流接线状态

以下节点已经接入 `LLMClient.generate_structured(...)`，并保留本地启发式兜底：

- `discover_opportunities`
- `generate_concepts`
- `simulate_users`
- `run_red_team`
- `assess_feasibility`
- `revise_concepts`
- `select_final_concept`
- `generate_proposal`

这意味着：

- 模型可用时，优先走真实结构化输出
- 模型不可用、OneAPI 不支持 `json_schema`、或返回不稳定时，会回退到启发式逻辑

## 说明

- 当前 `LLMClient` 已支持 `openai_compatible` 和 `oneapi`
- 当前结构化输出策略支持自动回退：优先 `json_schema`，失败后回退到“纯 JSON 文本 + Pydantic 校验”
- 还没有完全接入 LLM 的节点，仍可继续按同样方式扩展


