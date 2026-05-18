# ADR 0003 — 用 LiteLLM 作为 LLM 网关

- 状态:Accepted
- 日期:2026-05-18

## 背景

需要支持多模型(通义、DeepSeek、Claude、客户私有 Qwen)、按任务路由、统一成本统计、限流、回退。

## 决策

部署 **LiteLLM Proxy** 为统一 LLM 网关,所有业务/Agent 通过 OpenAI 兼容协议调用。

## 备选

- **Portkey**:商业 SaaS,私有化部署收费
- **直接 SDK 调用**:多模型切换重写代码,反模式
- **MSE Higress AI 网关**:阿里云原生,但定制空间小;可作为前置网关 + LiteLLM 后端

## 后果

正面:
- 业务代码零感知模型差异
- per-tenant / per-task 路由 + 配额
- Langfuse / Helicone 回调原生支持
- 语义缓存 + Redis,降低成本

负面:
- 自建 + 维护
- LiteLLM 自身成为关键路径,需要高可用部署(>= 3 副本)

## 实施要点

- 部署:`platform/litellm-config/` + `infra/helm/litellm/`
- 每个任务有显式 `model_name`,不允许业务直接指定模型 ID
- 必须接 Langfuse callback,每次调用记录 prompt_version
- fallback 策略写在 config,业务代码不写 if/else
