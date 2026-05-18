# [S0-T05] LiteLLM Proxy 部署

## Context
统一 LLM 网关,所有 Agent 通过 OpenAI 兼容协议调用。本任务部署 + 接通义千问 + DeepSeek。

## Inputs
- S0-T03(集群)
- ADR-0003

## Deliverables
- `services/llm-gateway/`(只放配置 + 适配,LiteLLM 本身用官方镜像):
  - `Dockerfile`:基于 `ghcr.io/berriai/litellm:main-stable`,COPY 配置
  - `config.yaml`:见下
  - `README.md`:本地启动 + ACK 部署
- `platform/litellm-config/config.yaml`:
  - `model_list` 包含:
    - `resume-screening` → DashScope Qwen-plus
    - `greeting-draft` / `reply-draft` → Qwen-max
    - `intent-classify` → Qwen-turbo
    - `education-extract` → Qwen-plus
    - `guardrail` → Qwen-turbo
    - `embedding` → Qwen text-embedding-v3
  - `router_settings.fallbacks`:resume-screening → reply-draft → DeepSeek
  - `litellm_settings.callbacks: [langfuse]`(占位,S0-T06 接)
  - `cache_params`:Redis,key 前缀 `llm:cache:`
  - `general_settings.master_key`:从 env 读
- `infra/helm/litellm/`:Helm chart,3 副本起,HPA(基于 CPU+RPS)
- `services/_shared/llm/client.py`:Python 端薄封装(封装 OpenAI client + headers + langfuse session_id 透传)

## Acceptance Criteria
```bash
docker compose -f docker-compose.dev.yml up -d litellm
curl http://localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"intent-classify","messages":[{"role":"user","content":"ping"}]}'
# 200,内容来自通义
```

## Non-Goals
- 不接客户私有 Qwen 模型(GA 私有化时做)
- 不做精细配额(S9 多租户 task)

## References
- ADR-0003
- LiteLLM proxy 官方文档

## Risks / Notes
- master_key 走 Nacos / external-secrets,不入仓
- DashScope endpoint 必须用 OpenAI 兼容入口(LiteLLM 已支持)
- 失败回退顺序谨慎:Qwen → DeepSeek,不要回退到 OpenAI(数据合规)
