#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT_DIR}"

docker compose -f docker-compose.dev.yml up -d postgres

cleanup() {
  docker compose -f docker-compose.dev.yml down -v
}
trap cleanup EXIT

for _ in {1..60}; do
  if docker compose -f docker-compose.dev.yml exec -T postgres pg_isready -U recruit -d recruit >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

docker compose -f docker-compose.dev.yml exec -T postgres pg_isready -U recruit -d recruit
docker compose -f docker-compose.dev.yml exec -T postgres psql -U recruit -d recruit -v ON_ERROR_STOP=1 < infra/db/init.sql

result="$(
  docker compose -f docker-compose.dev.yml exec -T postgres \
    psql -U recruit -d recruit -Atc "SELECT vector_dims(ARRAY[1,2,3]::vector);"
)"

if [[ "${result}" != "3" ]]; then
  echo "Expected pgvector dimension check to return 3, got: ${result}" >&2
  exit 1
fi

echo "pgvector smoke test returned ${result}"
