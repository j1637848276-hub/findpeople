# [S1-T01] iam-svc — JWT + RBAC + 多租户

## Context
所有业务服务的认证授权前置。多租户头校验 + 角色权限。

## Inputs
- S0-T04、S0-T08、S0-T10
- Playbook 02(API)

## Deliverables
- `services/iam-svc/`(用模板生成):
  - 实体:`Tenant`、`User`、`Role`、`Permission`、`UserRole`
  - 角色预设:`tenant_admin` / `recruiter` / `manager` / `auditor` / `system`
  - 权限格式:`<resource>:<action>`(如 `candidate:read`)
  - REST:
    - `POST /v1/auth/login`:用户名密码 → JWT(access 15min + refresh 7d)
    - `POST /v1/auth/refresh`
    - `GET /v1/me`
    - `POST /v1/tenants`(系统管理员)
    - CRUD users / roles
  - 中间件库 `services/_shared/auth/`:
    - `verify_jwt()` / `require_permission()` / `current_user()` / `current_tenant()`
    - 强制 `X-Tenant-Id` 与 JWT claim 一致
  - 密码用 argon2id 哈希
  - alembic 迁移
  - 单测 + 集成测试(testcontainers)
- 在 Higress 配置 JWT 校验插件(`infra/helm/higress/jwt.yaml`)

## Acceptance Criteria
```bash
# 启动 iam-svc
curl -X POST localhost:8001/v1/auth/login -d '{"username":"admin","password":"..."}'
# 拿到 token
curl localhost:8001/v1/me -H "Authorization: Bearer $T" -H "X-Tenant-Id: t1"
pytest services/iam-svc -q   # 全绿,覆盖率 >= 80%
```

## Non-Goals
- 不做 SSO(S9)
- 不做 SCIM(GA 后)

## References
- Playbook 02

## Risks / Notes
- JWT 签名密钥必须 RS256 + 非对称,公钥分发到所有服务
- 多租户校验要在最早的中间件做,避免下游误用
