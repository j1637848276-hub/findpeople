# [S-CAP-T08] HITL Console(验证码 / 登录过期 / 风控异常)

## Context
采集层显式失败语义中的"需人工"由统一 Console 处理。任务挂起 → 推送 → 人工处理 → 恢复。

## Inputs
- S-CAP-T01, S-CAP-T03, S-CAP-T10(本任务可与 T10 协作上线)
- 架构 §4.11

## Deliverables
- `services/platform-capture-svc/src/.../hitl/`:
  - `domain/hitl_task.py`:类型 = captcha / login_expired / abnormal_modal / second_confirmation
  - `application/dispatcher.py`:
    - 收到风险/异常 → 创建 `HITLTask`
    - 推送:notify-mcp(飞书机器人 + 工作台 + 短信兜底)
    - 默认 SLA:30min(可配置)
    - 超时 → 任务 fail + alert
  - `api/`:
    - `GET /v1/hitl/tasks` 列表
    - `POST /v1/hitl/tasks/{id}:resolve`(body:resolution、screenshot)
    - `POST /v1/hitl/tasks/{id}:fail`
  - 与 Capture DAG(T10)集成:发送 Temporal Signal `human_resolved`
- `apps/hr-console/`:
  - `/hitl` 路由:HITL 任务台
  - 卡片展示:任务类型 / 截图 / 倒计时 / 操作按钮
  - 验证码:UI 内输入框 → 回填浏览器
  - 登录过期:展示扫码二维码占位 → 客户线下扫码
- alembic:`hitl_tasks`

## Acceptance Criteria
```bash
pytest services/platform-capture-svc/tests/hitl -q
# E2E:模拟验证码弹窗 → HITL 任务出现 → UI 输入 → workflow 恢复
```

## Non-Goals
- 不做自动验证码识别(违规)
- 不做扫码登录自动化(必须客户人工扫)

## References
- 架构 §4.11
