# [S-CAP-T02] Account Pool + Browser Profile Pool

## Context
采集层的"驾驶员":每企业每平台 N 个账号,每账号一个独立 Browser Profile。需要加密存储、健康度评分、冷却调度,严禁同账号并发。

## Inputs
- S-CAP-T01
- `docs/architecture/04-capture-layer.md` §4.4 §4.5

## Deliverables
- `services/platform-capture-svc/`(本任务建立服务骨架):
  - `domain/account.py`:`CaptureAccount` 聚合
  - `domain/profile.py`:`BrowserProfile` 聚合
  - `infrastructure/profile_storage.py`:Profile 加密 → OSS,密钥来自 KMS,per-tenant
  - `application/scheduler.py`:
    - `pick_account(tenant, platform)`:健康度优先 + 冷却过滤 + 串行锁(Redis 分布式锁)
    - `pick_profile(account)`:绑定关系优先,fingerprint 一致性
    - 健康度评分公式:`f(连续可用天数, 验证码触发率, 登录稳定性, 风控告警次数)`
  - `api/`:
    - `POST /v1/accounts` 添加(扫码登录初始化)
    - `GET /v1/accounts` 列表 + 健康度
    - `POST /v1/accounts/{id}:cooldown` / `:resume` / `:disable`
    - `POST /v1/profiles/{id}:rotate-fingerprint`(管理后台手动)
  - alembic:`capture_accounts`、`capture_browser_profiles`
  - 严禁:明文密码;同账号并发(锁机制覆盖测试)
- 管理后台 `/admin/capture/accounts` 页面占位(实际页面 S11)

## Acceptance Criteria
```bash
pytest services/platform-capture-svc/tests/account -q
# 添加账号 → 扫码 → Profile 落库
# 同时申请同一账号两次,第二次会等待或拿到不同账号
```

## Non-Goals
- 不做指纹生成算法(GA);MVP 用 Playwright 默认 + storage_state 隔离
- 不做代理池(T03 中可选)

## References
- 架构 §4.4 §4.5

## Risks / Notes
- KMS BYOK,客户私有化场景必须支持客户自带密钥
- 账号 / Profile 数据严禁日志输出
