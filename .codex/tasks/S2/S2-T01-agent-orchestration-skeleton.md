# [S2-T01] agent-orchestration 服务骨架 + LangGraph 基座

## Context
所有 Agent 在此服务运行。本任务建骨架 + 通用基础设施(状态、checkpoint、追踪、入口 API)。

## Inputs
- S0-T05、S0-T06、S0-T08、S0-T09、S0-T10
- ADR-0002

## Deliverables
- `services/agent-orchestration/`:
  - `src/agent_orchestration/agents/__init__.py`:Agent 注册表
  - `src/agent_orchestration/core/`:
    - `base.py`:`BaseAgent` 抽象,要求每个 Agent 实现 `name`、`input_schema`、`output_schema`、`build_graph()`、`run()`
    - `state.py`:`BaseAgentState` TypedDict(messages, run_id, tenant_id, candidate_id, trace_id, errors)
    - `checkpoint.py`:LangGraph PostgresSaver 配置(用 PolarDB)
    - `errors.py`:`AgentNodeError`、`GuardrailRejected`、`ModelTimeout`
    - `nodes/llm.py`:通用 LLM 节点封装,接 llm-gateway + Langfuse + Instructor
    - `nodes/memory.py`:Memory 读写节点(占位,S6 实现)
    - `nodes/guardrail.py`:Guardrail 节点(占位,S7 实现)
  - `src/agent_orchestration/api/`:
    - `POST /v1/agents/{name}:run`:同步执行,返回结果
    - `POST /v1/agents/{name}:run-async`:异步,返回 run_id
    - `GET /v1/agent-runs/{run_id}`:状态/结果
    - `GET /v1/agent-runs/{run_id}/events`:SSE 流式
  - `src/agent_orchestration/persistence/agent_run.py`:`AgentRun` 表(id, agent_name, input, output, status, error, started_at, finished_at, prompt_version, tokens, cost, trace_id)
  - alembic 迁移
  - 测试:用一个 hello-world Agent 验证完整链路

## Acceptance Criteria
```bash
pytest services/agent-orchestration -q
# 启动后调用 hello agent,Langfuse 中可见 trace,DB agent_runs 表有记录
```

## Non-Goals
- 不实现具体 Agent(后续 task)
- 不做工作流编排(那是 Temporal 的事)

## References
- ADR-0002

## Risks / Notes
- LangGraph 的 checkpoint 用 PostgresSaver,确保多副本下不会冲突
- 入口 API 必须支持流式(SSE),HR 审核台体验依赖
