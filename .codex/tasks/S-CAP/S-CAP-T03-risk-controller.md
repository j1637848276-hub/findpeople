# [S-CAP-T03] Risk Controller + 节奏配置

## Context
采集层的灵魂。让采集行为像勤奋 HR,不像机器人。**避免与停止,不绕过**。

## Inputs
- S-CAP-T01, S-CAP-T02
- 架构 §4.6, §0 设计原则

## Deliverables
- `services/platform-capture-svc/src/.../risk/`:
  - `pacing.py`:节奏档 → `ActionThrottle`
    - gentle:动作间隔 18-35s,详情/批 ≤ 10,日上限 60
    - standard:动作间隔 8-25s,详情/批 ≤ 30,日上限 200
    - cautious:动作间隔 25-50s,详情/批 ≤ 5,日上限 30
  - `detector.py`:风险检测
    - 验证码 modal / 弹窗特征
    - 登录失效跳转 / 401 响应
    - 权益弹窗(开通会员 / 联系平台客服)
    - 异常 302 / 风控接口 200 但 body 异常
    - 频率限制响应
  - `policy.py`:命中风险后的策略
    - 立即停止当前 task
    - 标记账号 / profile 健康度下降 → 触发冷却
    - 写入 `risk_events` 表
    - 发布 `RiskEvent` 到 `capture.risk` topic
- `infra/config/risk-rules.yaml`:平台维度可配置
- 单测:模拟 5 类风险,Detector 100% 命中

## Acceptance Criteria
```bash
pytest services/platform-capture-svc/tests/risk -q
# 集成测试:
# 1. 节奏间隔随机但在区间内
# 2. 模拟验证码弹窗,task 自动停止 + risk_event 落库 + 账号进入 cooling
```

## Non-Goals
- 不做自动验证码识别(违反原则)
- 不做指纹欺骗 / 反风控绕过

## References
- 架构 §4.6
- ADR-0013

## Risks / Notes
- 严禁的动作显式列在代码注释 + Linter 检查关键字(captcha_solve / fingerprint_spoof / login_bypass 等)
- 风控规则变更必须发审计事件
