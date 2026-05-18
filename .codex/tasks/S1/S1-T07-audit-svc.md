# [S1-T07] audit-svc — 全量审计与事件溯源

## Context
合规与排错都需要"任何业务动作都能追溯到人 + 时间 + 内容"。本任务把 audit-svc 从 S1-T06 占位升级为完整审计中台。

## Inputs
- S1-T06、S0-T08

## Deliverables
- `services/audit-svc/`:
  - `domain/audit_log.py`:`AuditLog` 实体
    - 字段:`id, tenant_id, actor_type(user/system/agent), actor_id, action, resource_type, resource_id, before, after, reason, trace_id, occurred_at`
  - 双写策略:
    - PolarDB(短期热查,90 天保留)
    - SLS(长期冷藏,3 年保留)
  - 订阅范围:
    - 所有 `<service>.*` topic
    - 显式注册的关键命令(`POST /v1/audit:record`,业务服务内手动调用,记录非事件型动作:登录、配置变更、数据导出)
  - REST:
    - `GET /v1/audit-logs`:分页 + 过滤(tenant、actor、resource、action、time range)
    - `POST /v1/audit:record`:供业务服务记录非事件动作
    - `GET /v1/audit-logs/export`:CSV 异步导出
  - 写入幂等:`event_id` 唯一约束
  - alembic:`audit_logs` 表 + 复合索引
- `services/_shared/audit/`:Python 客户端,`audit.record(action=, resource=, ...)` 简化业务侧调用
- 单测 + 集成测试

## Acceptance Criteria
```bash
# 触发候选人导入 + 拉黑 + 登录
# audit-svc 可查到三条记录,trace_id 一致
pytest services/audit-svc -q
curl ".../v1/audit-logs?resource_type=candidate&resource_id=xxx"  # 时间序事件链
```

## Non-Goals
- 不做差异 diff 可视化(S10 数据中台)

## References
- US-08 / PRD 非功能

## Risks / Notes
- before/after 字段不能存原始 PII;敏感字段在审计前脱敏(只存 hash 或字段名)
- 审计写失败必须告警,但不能阻塞业务主流程(异步)
