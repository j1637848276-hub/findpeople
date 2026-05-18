# ADR 0002 — 选择 LangGraph 作为 Agent 框架

- 状态:Accepted
- 日期:2026-05-18

## 背景

招聘场景每个 Agent 都是多步流程(load → score → guardrail → persist),需要分支、状态保留、可恢复、可观测。

## 决策

采用 **LangGraph** 作为所有 Agent 的内部编排框架,与 Temporal 协同(Temporal 管 journey 级长流程,LangGraph 管单次 Agent run 内部步骤)。

## 备选

- **Dify**:适合 prompt/RAG 管理,不适合作为业务核心运行时
- **AutoGen**:多 Agent 对话好,状态化弱
- **CrewAI**:角色化抽象,不适合精细控制
- **Pydantic AI**:轻,但生态较新
- **手写 state machine**:可控,缺乏 streaming / checkpoint / 可视化

## 后果

正面:
- StateGraph 强类型,与 Pydantic 配合好
- Checkpointer 内建,可中断恢复
- 与 Langfuse / OpenTelemetry 集成成熟
- 单机内可以用,不绑定 LangChain 全家桶

负面:
- API 仍在演进
- 调试需要熟悉 graph 模式

## 实施要点

- 所有 Agent 在 `services/agent-orchestration/src/agents/<agent>.py`
- 每个 Agent 必须导出 `compile()` 后的实例 + 输入/输出 Pydantic 模型
- LLM 调用统一走 `llm-gateway`,不允许直连 SDK
- 节点失败必须抛 `AgentNodeError(retryable: bool, reason: str)`,由上层决定是否重试
