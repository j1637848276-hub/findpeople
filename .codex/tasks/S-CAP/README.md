# S-CAP — 数据采集层(Platform Capture Service)

> 在原 S2 之前/并行执行的新增 Sprint,W4-W5。
> 实施前必读:`docs/architecture/04-capture-layer.md` + `docs/adr/0013-capture-layer-as-platform.md`。

## 任务列表

| ID | 标题 | 关键交付 |
|---|---|---|
| S-CAP-T01 | capture-task-svc 骨架 | 任务模型 / Strategy Compiler / REST API |
| S-CAP-T02 | Account Pool + Browser Profile Pool | 账号 / Profile 加密存储 + 健康度 + 调度 |
| S-CAP-T03 | Risk Controller + 节奏配置 | 限速 / 节奏档 / 风险检测 / 自动冷却 |
| S-CAP-T04 | Adapter 抽象 + Adapter Health Monitor | 接口契约 + 选择器版本化 + 命中率监控 |
| S-CAP-T05 | ZhilianAdapter PoC | 搜索 + 列表 + 详情 三个动作 |
| S-CAP-T06 | 三级抽取引擎 | Network / DOM / Vision Parser |
| S-CAP-T07 | Raw Event Builder + 证据存储 | schema 校验 / OSS 证据 / RocketMQ 投递 |
| S-CAP-T08 | HITL Console | 验证码 / 登录过期 / 风控异常 |
| S-CAP-T09 | Consent Ledger + 合规网关 | 同意账本 + 动作前检查 + 删除链路 |
| S-CAP-T10 | Capture DAG(Temporal) | Workflow 编排 + Signal + 重放 |

## 依赖路径

```
S-CAP-T01 ──┐
S-CAP-T02 ──┤
S-CAP-T03 ──┼─→ S-CAP-T04 ─→ S-CAP-T05 ─→ S-CAP-T07 ─→ S-CAP-T10
S-CAP-T06 ──┘
S-CAP-T08(并行)
S-CAP-T09(在 T01 之后,T05 之前)
```

## 完成定义

- 智联搜索 → 列表 → 详情链路打通,产出 `RawCaptureEvent`
- 触发验证码可挂起 + 人工恢复
- Adapter 命中率 < 90% 自动熔断
- 全链路 trace 可在 ARMS 看到,审计在 audit-svc 可查
- 合规检查不通过的任务不会启动
