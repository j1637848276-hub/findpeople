# ADR 0010 — Instructor + Pydantic 强制结构化输出

- 状态:Accepted
- 日期:2026-05-18

## 背景

Agent 输出必须可被下游程序消费(数据库写入、状态机推进、UI 渲染)。让 LLM "自由文本 + JSON 提示"的方式不稳定,经常字段缺失、类型错乱。

## 决策

所有结构化 LLM 调用必须经过 **Instructor + Pydantic v2 Schema**,禁止裸 `chat.completions.create()`。

## 备选

- LangChain `with_structured_output`:抽象更重,版本变化频繁
- 自己写 JSON Schema validator + 重试:重新发明轮子
- function calling 直裸用:与 LiteLLM、不同模型表现差异大

## 后果

正面:
- 输出 schema 即代码,IDE 友好,审计天然
- Instructor 内置重试 + validator,失败率显著下降
- 与 Langfuse trace 结合,出问题可还原原文 + 校验失败原因

负面:
- 多一层抽象;如 Instructor 升级有 breaking 需要适配
- 部分极复杂 schema 模型仍可能失败,需有明确兜底(`decision=manual`)

## 实施要点

- `services/_shared/llm/structured.py`:统一封装,接 LiteLLM + Instructor + Langfuse callback
- 所有 Agent 输出 schema 集中放 `services/agent-orchestration/src/agent_orchestration/schemas/`,版本号字段必填
- 重试策略:最多 2 次,失败即返回 `decision=manual` + raw 文本入审计
