# [S0-T06] Langfuse 自部署 + LiteLLM 接入

## Context
LLM 可观测、prompt 版本管理、A/B 实验、回归测试都依赖 Langfuse。Day 1 装。

## Inputs
- S0-T03、S0-T04、S0-T05
- ADR-0011

## Deliverables
- `platform/langfuse/docker-compose.yml`:本地一键起(Langfuse + Postgres for Langfuse + ClickHouse 可选)
- `infra/helm/langfuse/`:K8s 部署 chart(自部署 Langfuse v3)
- `platform/langfuse/init/`:
  - `bootstrap.sh`:创建组织 / 项目 / API key,通过环境变量
  - `prompts/`:首批 prompt 占位(每个 Agent 一个空 prompt)
- `services/_shared/observability/langfuse_client.py`:Python 端封装
  - `get_client()` 单例
  - `trace()` / `span()` 上下文管理器
  - `get_prompt(name, version=None)` 拉取 prompt
- 修改 `platform/litellm-config/config.yaml`:启用 langfuse callback,host/api 从 env 读
- `docs/runbook/langfuse-setup.md`

## Acceptance Criteria
```bash
docker compose -f platform/langfuse/docker-compose.yml up -d
# 浏览器打开 http://localhost:3000,初始化后可登录

# 通过 LiteLLM 发一次调用
curl http://localhost:4000/v1/chat/completions ...

# 在 Langfuse traces 列表能看到这条记录,含 model / latency / cost
```

## Non-Goals
- 不做 LLM-as-judge 自动评估(S8)
- 不做 A/B 实验(S6 / S8)

## References
- ADR-0011
- Langfuse Self-Hosted 文档

## Risks / Notes
- Langfuse v3 需要 ClickHouse;MVP 可先用 v2(纯 PG)
- 私有化部署时 Langfuse 必须可断网运行(注意外部依赖)
