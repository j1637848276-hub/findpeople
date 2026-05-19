#!/usr/bin/env bash
set -euo pipefail

TEMPORAL_ADDRESS="${TEMPORAL_ADDRESS:-localhost:7233}"

namespace_exists() {
  temporal operator namespace describe "$1" --address "${TEMPORAL_ADDRESS}" >/dev/null 2>&1
}

ensure_namespace() {
  local namespace="$1"
  if namespace_exists "${namespace}"; then
    echo "Temporal namespace already exists: ${namespace}"
    return
  fi

  temporal operator namespace create "${namespace}" --retention 30d --address "${TEMPORAL_ADDRESS}"
}

temporal operator namespace create recruit --retention 30d --address "${TEMPORAL_ADDRESS}" >/dev/null 2>&1 || ensure_namespace recruit
temporal operator namespace create recruit-dev --retention 30d --address "${TEMPORAL_ADDRESS}" >/dev/null 2>&1 || ensure_namespace recruit-dev

echo "Temporal namespaces ready: recruit, recruit-dev"
