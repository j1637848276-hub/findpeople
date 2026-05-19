#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${LANGFUSE_ENV_FILE:-${ROOT_DIR}/.env}"

random_hex() {
  local bytes="${1:-32}"
  if command -v openssl >/dev/null 2>&1; then
    openssl rand -hex "${bytes}"
    return
  fi

  if command -v python3 >/dev/null 2>&1; then
    python3 -c "import secrets; print(secrets.token_hex(${bytes}))"
    return
  fi

  python -c "import secrets; print(secrets.token_hex(${bytes}))"
}

write_env() {
  umask 077
  cat >"${ENV_FILE}" <<EOF
NEXTAUTH_URL=${NEXTAUTH_URL:-http://localhost:3000}
NEXTAUTH_SECRET=${NEXTAUTH_SECRET:-$(random_hex 32)}
LANGFUSE_SALT=${LANGFUSE_SALT:-$(random_hex 16)}
LANGFUSE_ENCRYPTION_KEY=${LANGFUSE_ENCRYPTION_KEY:-$(random_hex 32)}
LANGFUSE_TELEMETRY_ENABLED=${LANGFUSE_TELEMETRY_ENABLED:-false}

LANGFUSE_POSTGRES_PASSWORD=${LANGFUSE_POSTGRES_PASSWORD:-$(random_hex 24)}
REDIS_AUTH=${REDIS_AUTH:-$(random_hex 24)}
CLICKHOUSE_USER=${CLICKHOUSE_USER:-clickhouse}
CLICKHOUSE_PASSWORD=${CLICKHOUSE_PASSWORD:-$(random_hex 24)}
MINIO_ROOT_USER=${MINIO_ROOT_USER:-minio}
MINIO_ROOT_PASSWORD=${MINIO_ROOT_PASSWORD:-$(random_hex 24)}

LANGFUSE_INIT_ORG_ID=${LANGFUSE_INIT_ORG_ID:-findpeople}
LANGFUSE_INIT_ORG_NAME=${LANGFUSE_INIT_ORG_NAME:-FindPeople}
LANGFUSE_INIT_PROJECT_ID=${LANGFUSE_INIT_PROJECT_ID:-recruit-agent}
LANGFUSE_INIT_PROJECT_NAME=${LANGFUSE_INIT_PROJECT_NAME:-Recruit Agent}
LANGFUSE_INIT_PROJECT_PUBLIC_KEY=${LANGFUSE_INIT_PROJECT_PUBLIC_KEY:-pk-lf-$(random_hex 16)}
LANGFUSE_INIT_PROJECT_SECRET_KEY=${LANGFUSE_INIT_PROJECT_SECRET_KEY:-sk-lf-$(random_hex 24)}
LANGFUSE_INIT_USER_EMAIL=${LANGFUSE_INIT_USER_EMAIL:?set LANGFUSE_INIT_USER_EMAIL}
LANGFUSE_INIT_USER_NAME=${LANGFUSE_INIT_USER_NAME:-FindPeople Admin}
LANGFUSE_INIT_USER_PASSWORD=${LANGFUSE_INIT_USER_PASSWORD:?set LANGFUSE_INIT_USER_PASSWORD}
EOF
}

write_env

cat <<EOF
Wrote ${ENV_FILE}

Next:
  docker compose --env-file ${ENV_FILE} -f ${ROOT_DIR}/docker-compose.yml up -d

For LiteLLM local tracing:
  export LANGFUSE_HOST=http://localhost:3000
  export LANGFUSE_OTEL_HOST=http://localhost:3000
  export LANGFUSE_PUBLIC_KEY=\$(grep '^LANGFUSE_INIT_PROJECT_PUBLIC_KEY=' ${ENV_FILE} | cut -d= -f2-)
  export LANGFUSE_SECRET_KEY=\$(grep '^LANGFUSE_INIT_PROJECT_SECRET_KEY=' ${ENV_FILE} | cut -d= -f2-)
EOF
