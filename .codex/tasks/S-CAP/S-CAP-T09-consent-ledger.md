# [S-CAP-T09] Consent Ledger + 合规网关

## Context
PIPL / 网安法 / 数据安全法的合规底座。任何采集 / 触达动作前必经合规检查;候选人删除链路统一走此服务。

## Inputs
- S1-T07(audit-svc), S-CAP-T01
- 架构 §9, ADR-0007 / 0009 / 0013

## Deliverables
- `services/consent-svc/`(新增独立服务):
  - `domain/consent.py`:
    - `ConsentRecord`:`subject_id`(候选人/未识别)、`source`、`basis`、`purpose`、`scope`、`granted_at`、`expires_at`、`revoked_at`
    - 合法依据枚举:`tenant_account` / `opt_in` / `contract` / `legitimate_interest` / `public`
  - `application/gate.py`:
    - `check_capture(task) -> Decision`:依据租户配置 + 任务参数判定 allow / deny / require_consent
    - `check_action(candidate_id, action) -> Decision`:触达动作前调用
  - `api/`:
    - `POST /v1/consent` 录入
    - `POST /v1/consent:check`(给采集层 / 工作流层调用)
    - `POST /v1/consent/{subject}:revoke`
    - `POST /v1/erasure` 启动删除流程
  - `application/erasure_workflow.py`:Temporal Workflow,级联清理
    - candidate-svc / conversation-svc / education-check-svc / memory-svc / file-svc / OSS / Langfuse
    - 24h SLA + 出具回执 + 审计
- 集成:
  - capture-task-svc 创建任务时调 `:check`
  - notify-mcp 发送前调 `:check`
- alembic:`consent_records`、`erasure_requests`

## Acceptance Criteria
```bash
pytest services/consent-svc -q
# 创建 task 缺 consent_basis → 拒绝
# 录入 consent + 创建 task → 通过
# 触发 erasure → 24h(测试用 1min)级联清理完成 + 回执
```

## Non-Goals
- 不做候选人自助 portal(GA)

## References
- ADR-0007, ADR-0013
- PRD 06 第 6.6 节
