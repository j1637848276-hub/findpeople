# [S-CAP-T10] Capture DAG(Temporal Workflow + 重放)

## Context
把单次采集任务表达成 Temporal Workflow,串起 Strategy → Account → Browser → Adapter → Risk → Extraction → Event。支持 Signal、超时、重试、暂停恢复、Replay。

## Inputs
- S-CAP-T01..T09
- ADR-0001, 架构 §4.3

## Deliverables
- `services/recruit-flow-svc/src/.../workflows/capture_journey.py`:
  - `CaptureJourneyWorkflow`:
    - 输入:`task_id`
    - 步骤(Activity):
      1. `compile_strategy`
      2. `consent_check`
      3. `pick_account_profile`
      4. `open_browser`
      5. `adapter_action_loop`(列表 / 详情)
      6. `build_and_publish_events`
      7. `close_browser`
    - Signals:`pause` / `resume` / `cancel` / `human_resolved` / `risk_blocked`
    - 异常分类:可重试 / 不可重试 / 需人审
- `services/recruit-flow-svc/src/.../activities/capture/`:实现以上 Activity
  - 每个 Activity 必须发 `RecruitFlowSignal` / 关键事件
  - 失败必须落 `risk_events` / `capture_task_steps`
- 重放能力:
  - Workflow 可凭 `task_id` 从 `raw_capture_events` + 证据 重放下游(无需重新采集)
  - 命令:`python scripts/capture/replay.py --task <id>`
- 单测 + Temporal 集成测试

## Acceptance Criteria
```bash
# 启动 worker + 触发任务
python -m platform_capture_svc.worker &
curl -X POST .../v1/capture-tasks -d '{"platform":"zhilian","source":"search","query":{"keywords":["助教"]}}'
# Temporal UI 看到 workflow 历史
# 模拟验证码 → workflow 挂起 → HITL resolve → 恢复 → 完成
# replay 命令可重新生成事件而不真采
```

## Non-Goals
- 不做跨平台多任务编排(GA)

## References
- ADR-0001, ADR-0013
- 架构 §4.3
