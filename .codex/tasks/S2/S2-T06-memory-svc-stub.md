# [S2-T06] memory-svc 占位 + 接口契约

## Context
S6 才正式实现 Memory 四层,但 S2 阶段所有 Agent 已经在调用,需要先把契约和占位实现给到。

## Inputs
- S2-T01
- 架构 `02-memory.md`

## Deliverables
- `services/memory-svc/`:
  - REST:
    - `GET /v1/memory/working/{run_id}`
    - `POST /v1/memory/episodes`(append)
    - `GET /v1/memory/episodes?candidate_id=&since=&limit=`
    - `GET /v1/memory/semantic/{candidate_id}`
    - `PATCH /v1/memory/semantic/{candidate_id}`
    - `POST /v1/memory/procedural`(record outcome)
    - `GET /v1/memory/procedural?context=...`
  - 占位实现:
    - Working / Semantic 直接读写 PolarDB(JSONB)
    - Episodic 读写 PolarDB(无向量,占位)
    - Procedural 返回空数组
  - alembic:`episodes`、`candidate_semantic`、`strategies` 表骨架(向量列预留,S6 真正用)
- `services/_shared/memory/client.py`:Python 客户端,封装上述 API
- `services/agent-orchestration/src/agent_orchestration/core/nodes/memory.py`:
  - LangGraph 节点:`load_memory`(读 episodic + semantic + procedural 注入 state)
  - 节点:`persist_memory`(把本轮交互写回)
- 单测

## Acceptance Criteria
```bash
curl localhost:8007/v1/memory/semantic/{cand_id}  # 200,返回 {} 或现有
curl -X POST localhost:8007/v1/memory/episodes -d '{"candidate_id":"...","event_type":"reply","summary":"..."}'
pytest services/memory-svc -q
```

## Non-Goals
- 不做向量检索(S6)
- 不接 mem0(S6)

## References
- 架构 02

## Risks / Notes
- 接口先行,避免 S6 改动牵连大批 Agent
