# Shared Alembic template

Copy this directory into a service as `alembic/`, then set the service-specific
model metadata import path through `ALEMBIC_TARGET_METADATA`.

Example:

```bash
export DATABASE_URL=postgresql://recruit:recruit@localhost:5432/recruit
export ALEMBIC_TARGET_METADATA=candidate_svc.models:metadata
alembic revision --autogenerate -m "create candidate tables"
alembic upgrade head
```

Every business table migration must:

- include `tenant_id uuid NOT NULL`
- enable PostgreSQL Row Level Security
- create a tenant policy based on `iam.current_tenant_id()`
- include `tenant_id` in leading index columns for tenant-scoped queries
- avoid logging plaintext PII in migration hooks or data backfills
