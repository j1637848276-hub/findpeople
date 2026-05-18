# [S0-T04] PolarDB-PG 实例 + Schema 迁移基座

## Context
所有业务数据 + 向量检索都依赖 PolarDB-PG。本任务建库 + 工具链。

## Inputs
- S0-T03(IaC 已就绪)
- ADR-0005、0007

## Deliverables
- `infra/terraform/polardb.tf`:实例完整定义(4C16G 主备 + 200G + TDE 加密)
- `services/_shared/db/`:Python 共享模块
  - `engine.py`:SQLAlchemy 2.0 异步引擎工厂(从环境读 DSN)
  - `base.py`:`DeclarativeBase` + 公共字段(id、tenant_id、created_at、updated_at、deleted_at)
  - `pgvector_types.py`:`Vector(N)` 字段类型封装
- `infra/db/init.sql`:
  - `CREATE EXTENSION pgvector;`
  - `CREATE EXTENSION pg_trgm;`
  - `CREATE EXTENSION pgcrypto;`(加密)
  - `CREATE SCHEMA candidate, job, conversation, recruit_flow, review, education, audit, agent, memory, rag, iam;`
- `services/_shared/db/alembic_template/`:每个服务可继承的 alembic 模板
- `docs/runbook/db-setup.md`

## Acceptance Criteria
```bash
# 本地用 docker-compose 起 postgres + pgvector
docker compose -f docker-compose.dev.yml up -d postgres
psql -h localhost -U recruit -d recruit -f infra/db/init.sql
psql -h localhost -U recruit -d recruit -c "SELECT vector_dims(ARRAY[1,2,3]::vector);"
# 输出 3
```

## Non-Goals
- 不建业务表(后续各服务 task 内做 alembic 迁移)
- 不做读写分离(GA 再做)

## References
- ADR-0005、0007

## Risks / Notes
- pgvector 索引选 IVFFlat 起步;数据量大后切 HNSW
- TDE 加密在阿里云侧打开,客户端无感
