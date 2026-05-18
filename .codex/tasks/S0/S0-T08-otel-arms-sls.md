# [S0-T08] OpenTelemetry + ARMS / SLS 接入

## Context
全链路 trace + 结构化日志。是任何生产系统的最低要求。

## Inputs
- S0-T03

## Deliverables
- `services/_shared/observability/`:
  - `otel.py`:`init_otel(service_name)` 初始化 tracer / meter,自动 instrument FastAPI / SQLAlchemy / httpx / aiokafka(RocketMQ)
  - `logging.py`:`init_logging()` 结构化 JSON 日志,字段:`ts level service trace_id span_id tenant_id msg`
  - `middleware.py`:FastAPI 中间件,提取/注入 traceparent、tenant_id
- `infra/helm/_template/`:模板加 OpenTelemetry sidecar / 环境变量
- `infra/otel-collector/`:Collector 配置,后端导出到 ARMS;日志通过 stdout 由 SLS 采集
- `docs/runbook/observability.md`

## Acceptance Criteria
```bash
# 起 hello-world FastAPI service + 调一次 LiteLLM
# 在 ARMS 看到完整 trace:HTTP → LiteLLM → DashScope
# 在 SLS 看到结构化日志,含 trace_id
# trace_id 与 Langfuse 中的 trace 可关联
```

## Non-Goals
- 不做告警规则(S11/S12)

## References
- ADR-0011

## Risks / Notes
- ARMS 凭据 / SLS Project 走 external-secrets
- 本地 dev 环境用 Tempo + Loki 替代,接口一致
