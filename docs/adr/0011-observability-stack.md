# ADR 0011 — 可观测性栈:Langfuse + OpenTelemetry + ARMS / SLS

- 状态:Accepted
- 日期:2026-05-18

## 背景

LLM 系统调试与改进高度依赖"看见"。同时业务运维也要看 SLO、链路、日志。需要在一个体系里把传统 APM 与 LLM Trace 打通。

## 决策

三层组合:

| 层 | 工具 | 用途 |
|---|---|---|
| 业务/系统 trace | OpenTelemetry SDK + ARMS | HTTP / DB / MQ 链路与 P95 |
| 业务/系统 日志 | 结构化 JSON → SLS | 全文检索、合规审计 |
| LLM trace | Langfuse(自部署) | prompt 版本、token、延迟、成本、A/B、评估 |

关联键:OTel `trace_id` 同时写入 Langfuse `metadata.trace_id`,实现"从 ARMS 一条慢请求一键跳到 Langfuse 看 LLM 详情"。

## 备选

- 全量自研:不可能
- 全量 SaaS(Datadog / Helicone):中国合规与数据出境问题
- 只有 OTel 不接 Langfuse:LLM 维度信息缺失,prompt 版本管理困难

## 后果

正面:
- 一条客户投诉可定位到具体 trace + prompt 版本 + 模型 + token + 成本
- prompt 改进 / 模型切换 / A/B 实验有数据闭环
- 自部署满足私有化客户对数据不出域的要求

负面:
- 三套系统的运维负担,需要 Helm chart + Runbook 一并交付
- Langfuse v3 依赖 ClickHouse,资源占用增加

## 实施要点

- `services/_shared/observability/`:统一初始化,任何 service 一行接入
- 全部 LLM 调用必须经 LiteLLM + Langfuse callback,任何旁路调用 CI 拦截
- 日志 PII 自动脱敏(交叉引用 ADR-0007)
- 告警规则归类:基础设施 / 业务 SLO / LLM 质量(评估指标偏移)
