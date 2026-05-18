# [S-CAP-T01] capture-task-svc 骨架

## Context
采集任务的入口与生命周期管理。任务由 HR / 需求理解 Agent / 系统调度三种来源触发,统一进此服务。

## Inputs
- S0-T04, S0-T07, S0-T09, S0-T10
- `docs/architecture/04-capture-layer.md`
- `docs/adr/0013-capture-layer-as-platform.md`

## Deliverables
- `services/capture-task-svc/`(模板生成):
  - `domain/capture_task.py`:`CaptureTask` 聚合根
    - 字段对齐架构文档 §4.1
    - 状态机:created → running → paused / risk_blocked / captcha_required → resumed → completed / failed / cancelled
  - `domain/strategy.py`:`StrategyProfile`(gentle / standard / cautious),编译为执行参数
  - `application/strategy_compiler.py`:把 task + 账号健康度 → 执行参数
  - `api/tasks.py`:
    - `POST /v1/capture-tasks` 创建
    - `GET /v1/capture-tasks/{id}` 查询
    - `POST /v1/capture-tasks/{id}:pause` / `:resume` / `:cancel`
    - `GET /v1/capture-tasks` 列表(过滤 status / platform / created_by)
  - alembic 迁移:`capture_tasks` + `capture_task_steps`
  - `RecruitFlowSignal` 事件入 RocketMQ(`capture.task` topic)

## Acceptance Criteria
```bash
pytest services/capture-task-svc -q
# 启动后
curl -X POST .../v1/capture-tasks \
  -H "X-Tenant-Id: t1" -H "Authorization: Bearer $T" \
  -d '{"platform":"zhilian","source":"search","query":{"keywords":["助教"]}}'
# 返回 task_id, status=created
curl ".../v1/capture-tasks/{id}"
```

## Non-Goals
- 不做实际采集执行(由 S-CAP-T10 Temporal workflow 负责)
- 不做账号选择(T02)
- 不做风控判断(T03)

## References
- 架构文档 §4.1 §4.2

## Risks / Notes
- 任务必须带 `consent_basis`,缺失即拒绝创建(S-CAP-T09 接入合规网关后强制)
