# Langfuse Setup Runbook

Langfuse is the LLM observability and prompt registry for FindPeople. All LLM
traffic still goes through LiteLLM; Langfuse receives traces through LiteLLM's
callback and through shared service instrumentation.

## Local startup

Generate a local `.env` file. The script writes random local-only secrets and
uses Langfuse headless initialization variables for the first organization,
project and API key.

```bash
LANGFUSE_INIT_USER_EMAIL=admin@example.com \
LANGFUSE_INIT_USER_PASSWORD='replace-with-local-password' \
  bash platform/langfuse/init/bootstrap.sh
```

Start Langfuse v3 and its local dependencies:

```bash
docker compose --env-file platform/langfuse/.env \
  -f platform/langfuse/docker-compose.yml up -d
```

Open `http://localhost:3000` and sign in with the bootstrap user.

## Connect LiteLLM locally

Export the generated Langfuse project keys before starting LiteLLM:

```bash
set -a
. platform/langfuse/.env
set +a

export LANGFUSE_HOST=http://localhost:3000
export LANGFUSE_OTEL_HOST=http://localhost:3000
export LANGFUSE_PUBLIC_KEY="${LANGFUSE_INIT_PROJECT_PUBLIC_KEY}"
export LANGFUSE_SECRET_KEY="${LANGFUSE_INIT_PROJECT_SECRET_KEY}"
docker compose -f docker-compose.dev.yml up -d litellm
```

Send a LiteLLM request through a route such as `intent-classify`. The trace
should appear in Langfuse with model, latency and cost metadata after the
callback flushes.

## ACK deployment

The Helm chart deploys Langfuse web and worker pods plus a single-node
ClickHouse StatefulSet for the dev profile. For production, prefer managed or
dedicated ClickHouse and override `clickhouse.enabled=false` with the external
connection values supplied by External Secrets.

Expected External Secret keys:

```text
DATABASE_URL
DIRECT_URL
NEXTAUTH_SECRET
SALT
ENCRYPTION_KEY
CLICKHOUSE_USER
CLICKHOUSE_PASSWORD
REDIS_HOST
REDIS_PORT
REDIS_AUTH
LANGFUSE_S3_EVENT_UPLOAD_ACCESS_KEY_ID
LANGFUSE_S3_EVENT_UPLOAD_SECRET_ACCESS_KEY
LANGFUSE_S3_EVENT_UPLOAD_ENDPOINT
LANGFUSE_S3_MEDIA_UPLOAD_ACCESS_KEY_ID
LANGFUSE_S3_MEDIA_UPLOAD_SECRET_ACCESS_KEY
LANGFUSE_S3_MEDIA_UPLOAD_ENDPOINT
LANGFUSE_INIT_ORG_ID
LANGFUSE_INIT_PROJECT_ID
LANGFUSE_INIT_PROJECT_PUBLIC_KEY
LANGFUSE_INIT_PROJECT_SECRET_KEY
LANGFUSE_INIT_USER_EMAIL
LANGFUSE_INIT_USER_PASSWORD
```

Deploy:

```bash
helm upgrade --install langfuse infra/helm/langfuse \
  --namespace recruit-observability \
  --create-namespace
```

LiteLLM pods need these secret-backed env vars:

```text
LANGFUSE_HOST
LANGFUSE_OTEL_HOST
LANGFUSE_PUBLIC_KEY
LANGFUSE_SECRET_KEY
```

## Safety

Do not send raw resume text, phone, email, candidate name or ID card values to
Langfuse metadata. Use the shared `services._shared.observability.langfuse_client`
helpers so common PII keys are redacted before observations are created.
