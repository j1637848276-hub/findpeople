# ADR 0012 — 多租户 row-level 隔离起步

- 状态:Accepted
- 日期:2026-05-18

## 背景

平台同时面向多个企业客户(私有化部署 + 公共云 SaaS 两条路线并行)。需要确保:
- 任何 SQL / API 调用不能跨租户读到彼此数据
- 私有化客户可以独立升级、单独配额
- 同一套代码不能因为多租户带来过多分支

## 决策

- **存储隔离**:**单库多 schema 不用**;统一一个 PolarDB 实例,**所有业务表 `tenant_id NOT NULL`** + **PostgreSQL Row Level Security (RLS) policy**。
- **应用隔离**:每次请求由 IAM 中间件解析 JWT + `X-Tenant-Id`,设置 `SET LOCAL app.tenant_id = '...'`,RLS 自动过滤。
- **大客户**:可按需切换为独立数据库实例(同一套 Helm chart,只换 datasource);代码不变。
- **私有化客户**:本身只有一个租户,RLS 仍然保留,默认 `tenant_id = customer-id`,与公共云形态完全一致。

## 备选

- 单库多 schema:数据库连接池放大、迁移成本高、备份恢复复杂
- 每客户一个数据库:运维成本随客户数线性上涨
- 应用层手动加 `WHERE tenant_id = ?`:容易漏写,事故风险大

## 后果

正面:
- 一致的代码与运维体验
- RLS 由数据库强制,即使应用层漏写也安全
- 大客户 / 高合规客户可平滑升级到独立实例

负面:
- 所有索引都得包含 `tenant_id`(性能 + 体积)
- RLS policy 维护成本(用 alembic 模板自动生成)
- 跨租户分析(平台运营报表)需要专用系统账户绕过 RLS,审计严格

## 实施要点

- `services/_shared/db/session.py`:`SafeSession` 自动 `SET LOCAL app.tenant_id`,无 tenant_id 抛错
- alembic 模板:每张业务表自动加 `tenant_id` + RLS policy
- 系统账户(Worker / 平台运营)走专用 role,显式 `BYPASSRLS`,操作必入审计
