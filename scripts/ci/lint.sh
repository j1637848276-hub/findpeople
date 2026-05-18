#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT_DIR}"

target="${1:-all}"

usage() {
  echo "Usage: scripts/ci/lint.sh [all|--python|--node]"
}

has_python_sources() {
  local paths=("$@")
  [[ ${#paths[@]} -gt 0 ]] || return 1
  find "${paths[@]}" -name "*.py" -print -quit | grep -q .
}

run_python_lint() {
  local paths=()
  for path in services mcp-servers tests; do
    [[ -d "${path}" ]] && paths+=("${path}")
  done

  if ! has_python_sources "${paths[@]}"; then
    echo "No Python sources found; skipping ruff and mypy."
    return 0
  fi

  uv run ruff format --check "${paths[@]}"
  uv run ruff check "${paths[@]}"
  uv run mypy "${paths[@]}"
}

has_root_eslint_config() {
  find . \
    -path "./.git" -prune -o \
    -path "./node_modules" -prune -o \
    -path "./.venv" -prune -o \
    -name "eslint.config.*" -print -quit | grep -q .
}

run_typescript_checks() {
  mapfile -t tsconfigs < <(
    find apps packages mcp-servers \
      -path "*/node_modules" -prune -o \
      -name "tsconfig.json" -type f -print 2>/dev/null || true
  )

  if [[ ${#tsconfigs[@]} -eq 0 ]]; then
    echo "No TypeScript configs found; skipping tsc."
    return 0
  fi

  pnpm exec tsc --version >/dev/null
  for tsconfig in "${tsconfigs[@]}"; do
    pnpm exec tsc --noEmit --pretty false --project "${tsconfig}"
  done
}

run_node_lint() {
  pnpm turbo run lint

  if has_root_eslint_config; then
    pnpm exec eslint --version >/dev/null
    pnpm exec eslint .
  else
    echo "No root ESLint config found; package lint scripts are handled by Turbo."
  fi

  run_typescript_checks
}

case "${target}" in
  all)
    run_python_lint
    run_node_lint
    ;;
  --python)
    run_python_lint
    ;;
  --node)
    run_node_lint
    ;;
  -h|--help)
    usage
    ;;
  *)
    usage
    exit 64
    ;;
esac
