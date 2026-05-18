#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT_DIR}"

target="${1:-all}"

usage() {
  echo "Usage: scripts/ci/test.sh [all|--python|--node]"
}

has_python_tests() {
  local paths=("$@")
  [[ ${#paths[@]} -gt 0 ]] || return 1
  find "${paths[@]}" \( -name "test_*.py" -o -name "*_test.py" \) -print -quit | grep -q .
}

run_python_tests() {
  local paths=()
  for path in services mcp-servers tests; do
    [[ -d "${path}" ]] && paths+=("${path}")
  done

  if ! has_python_tests "${paths[@]}"; then
    echo "No Python tests found; skipping pytest."
    return 0
  fi

  uv run pytest
}

has_root_vitest_config() {
  find . \
    -path "./.git" -prune -o \
    -path "./node_modules" -prune -o \
    -path "./.venv" -prune -o \
    -name "vitest.config.*" -print -quit | grep -q .
}

run_node_tests() {
  pnpm turbo run test

  if has_root_vitest_config; then
    pnpm exec vitest --version >/dev/null
    pnpm exec vitest run
  else
    echo "No root Vitest config found; package test scripts are handled by Turbo."
  fi
}

case "${target}" in
  all)
    run_python_tests
    run_node_tests
    ;;
  --python)
    run_python_tests
    ;;
  --node)
    run_node_tests
    ;;
  -h|--help)
    usage
    ;;
  *)
    usage
    exit 64
    ;;
esac
