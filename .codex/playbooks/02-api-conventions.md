# Codex Playbook 02 — API Conventions

## REST 设计原则

- 资源命名复数:`/candidates`、`/jobs`
- 子资源:`/candidates/{id}/messages`
- 动作端点(非 CRUD):`/candidates/{id}:blacklist`(冒号语法)
- 版本:URL 前缀 `/v1`
- 认证:`Authorization: Bearer <jwt>`
- 多租户:`X-Tenant-Id` 必填,网关校验

## 统一响应

```json
{
  "code": "OK",
  "data": { ... },
  "trace_id": "..."
}
```

错误:
```json
{
  "code": "CANDIDATE_NOT_FOUND",
  "message": "Candidate xxx not found",
  "details": {},
  "trace_id": "..."
}
```

错误码命名:`<DOMAIN>_<REASON>`,大写下划线。

## 分页

```
GET /v1/candidates?cursor=xxx&limit=50&sort=-created_at
```

返回:
```json
{
  "code": "OK",
  "data": {
    "items": [...],
    "next_cursor": "xxx",
    "has_more": true
  }
}
```

不允许 offset 分页(招聘库可能 100 万行)。

## 时间

- 接口字段统一 `*_at`,UTC,RFC3339
- 字段命名:`created_at` / `updated_at` / `deleted_at` / `expires_at`

## OpenAPI

- 每个服务必须在 `services/<svc>/openapi.yaml` 维护契约
- CI 检查 OpenAPI 与代码一致(fastapi 自动生成 + diff)
- 跨服务调用走 `packages/sdk` 自动生成的 client

## 内部 RPC

服务间通信:**默认走领域事件(RocketMQ),只在强一致场景走 HTTP**。

HTTP 内部调用走 MSE Higress,带 `X-Internal-Token` 头。

## Webhook

外部 webhook 入口统一前缀 `/webhooks/<source>`,签名验证 + 幂等(基于 `X-Idempotency-Key`)。

## 流式

LLM 输出流式必须 SSE:`text/event-stream`,事件名 `delta` / `done` / `error`。
