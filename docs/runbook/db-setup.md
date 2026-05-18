# Database setup runbook

This runbook covers the S0 database foundation: PolarDB for PostgreSQL,
pgvector, schema bootstrap and the shared SQLAlchemy/Alembic tooling.

## Local pgvector database

Start PostgreSQL with pgvector:

```bash
docker compose -f docker-compose.dev.yml up -d postgres
```

Initialize extensions and schemas:

```bash
psql -h localhost -U recruit -d recruit -f infra/db/init.sql
```

Verify pgvector:

```bash
psql -h localhost -U recruit -d recruit -c "SELECT vector_dims(ARRAY[1,2,3]::vector);"
```

Expected output:

```text
 vector_dims
-------------
           3
```

The local password is `recruit` and exists only for local development. Do not
reuse it outside `docker-compose.dev.yml`.

## PolarDB provisioning

S0-T04 extends the Terraform base with a PolarDB for PostgreSQL cluster:

- engine: PostgreSQL
- version: `14`
- node class: `polar.pg.x4.large` (4 vCPU / 16 GiB)
- node count: `2`
- reserved storage: `200 GiB`
- TDE: `Enabled`
- storage type: `PSL4`

The default Terraform mode remains dry-run:

```bash
cd infra/terraform
terraform init -backend=false
terraform validate
terraform plan
```

For a real environment, set `enable_cloud_resources = true` in the environment
tfvars file and provide Alibaba Cloud credentials through CI secrets or a local
secure shell environment. Do not commit credentials or tfstate.

## Runtime DSN

Services read the database connection from `DATABASE_URL`:

```bash
DATABASE_URL=postgresql://recruit:recruit@localhost:5432/recruit
```

The shared engine helper converts `postgresql://` or `postgres://` to
`postgresql+asyncpg://` for SQLAlchemy async engines.

## Shared SQLAlchemy base

Services should inherit from:

```python
from services._shared.db import Base, TenantTimestampMixin


class Candidate(TenantTimestampMixin, Base):
    __tablename__ = "candidates"
    __table_args__ = {"schema": "candidate"}
```

`TenantTimestampMixin` adds:

- `id uuid primary key`
- `tenant_id uuid not null`
- `created_at timestamptz`
- `updated_at timestamptz`
- `deleted_at timestamptz null`

## RLS pattern

Every business table migration must enable RLS:

```sql
ALTER TABLE candidate.candidates ENABLE ROW LEVEL SECURITY;
ALTER TABLE candidate.candidates FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation_candidate_candidates
  ON candidate.candidates
  USING (tenant_id = iam.current_tenant_id())
  WITH CHECK (tenant_id = iam.current_tenant_id());
```

Application sessions must set the tenant id inside the transaction:

```sql
SET LOCAL app.tenant_id = '00000000-0000-0000-0000-000000000000';
```

System roles that need cross-tenant operations must be explicit, audited and
granted through a separate security review.

## Alembic template

Copy the shared template into a service:

```bash
cp -R services/_shared/db/alembic_template services/candidate-svc/alembic
cp services/_shared/db/alembic_template/alembic.ini.tpl services/candidate-svc/alembic.ini
```

Set metadata import path before generating revisions:

```bash
export ALEMBIC_TARGET_METADATA=candidate_svc.models:metadata
alembic revision --autogenerate -m "create candidate tables"
```

Migration scripts must not include plaintext PII or log sensitive values.

## Vector columns

Use the shared pgvector type wrapper:

```python
from services._shared.db import Vector

embedding = mapped_column(Vector(1536), nullable=False)
```

Start with IVFFlat indexes in service-owned migrations. Move to HNSW or
OpenSearch only when the ADR-0005 thresholds are reached.
