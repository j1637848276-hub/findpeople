# [S0-T07] Temporal 集群部署

## Context
招聘旅程长流程的核心引擎。本任务部署 + 跑通 hello-world。

## Inputs
- S0-T03、S0-T04
- ADR-0001

## Deliverables
- `infra/temporal/`:
  - `helm-values.yaml`:基于官方 helm chart,namespace=`recruit`,后端用 PolarDB
  - `bootstrap.sh`:创建 namespace `recruit`、`recruit-dev`,设置 retention=30d
- `services/_shared/temporal/`:Python 共享库
  - `client.py`:`get_client()` 单例,接 OpenTelemetry
  - `worker.py`:Worker 启动模板
  - `interceptors.py`:tenant_id 透传、Langfuse trace 关联
- `services/recruit-flow-svc/src/recruit_flow_svc/workflows/hello.py`:
  - `HelloWorkflow`,调用 `say_hello` activity
- `services/recruit-flow-svc/src/recruit_flow_svc/main.py`:
  - 启动 Worker,注册 HelloWorkflow + activity
- `services/recruit-flow-svc/Dockerfile`、`pyproject.toml`、`README.md`
- `scripts/temporal/start-hello.py`:client 触发 HelloWorkflow

## Acceptance Criteria
```bash
# 起 Temporal + worker
docker compose -f docker-compose.dev.yml up -d temporal
python services/recruit-flow-svc/src/recruit_flow_svc/main.py &
python scripts/temporal/start-hello.py
# 输出 "Hello, world"
# Temporal Web UI(localhost:8233)能看到 workflow 历史
```

## Non-Goals
- 不实现 CandidateJourney(S5)

## References
- ADR-0001
- Temporal Python SDK 文档

## Risks / Notes
- workflow 代码 deterministic 约束:不准用 `datetime.now()`、`random`、文件 IO,必须经 activity
- 升级 SDK 与 server 版本必须协调;锁版本
