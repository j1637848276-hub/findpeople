from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import yaml

ROOT_DIR = Path(__file__).resolve().parents[2]
LANGFUSE_DIR = ROOT_DIR / "platform" / "langfuse"
COMPOSE_FILE = LANGFUSE_DIR / "docker-compose.yml"
HELM_VALUES = ROOT_DIR / "infra" / "helm" / "langfuse" / "values.yaml"


def test_langfuse_local_compose_has_required_v3_dependencies() -> None:
    config = cast(dict[str, Any], yaml.safe_load(COMPOSE_FILE.read_text(encoding="utf-8")))
    services = config["services"]

    assert {"langfuse-web", "langfuse-worker", "postgres", "redis", "clickhouse", "minio"} <= set(
        services
    )
    assert services["langfuse-web"]["ports"] == ["3000:3000"]
    assert services["langfuse-web"]["depends_on"]["clickhouse"]["condition"] == "service_healthy"
    assert services["langfuse-worker"]["depends_on"]["minio"]["condition"] == "service_healthy"


def test_langfuse_compose_requires_runtime_secrets_in_env() -> None:
    config = cast(dict[str, Any], yaml.safe_load(COMPOSE_FILE.read_text(encoding="utf-8")))
    web_env = config["services"]["langfuse-web"]["environment"]

    assert web_env["LANGFUSE_INIT_ORG_ID"] == "${LANGFUSE_INIT_ORG_ID:?set LANGFUSE_INIT_ORG_ID}"
    assert web_env["LANGFUSE_INIT_PROJECT_ID"] == (
        "${LANGFUSE_INIT_PROJECT_ID:?set LANGFUSE_INIT_PROJECT_ID}"
    )
    assert web_env["SALT"] == "${LANGFUSE_SALT:?set LANGFUSE_SALT}"
    assert web_env["ENCRYPTION_KEY"] == "${LANGFUSE_ENCRYPTION_KEY:?set LANGFUSE_ENCRYPTION_KEY}"


def test_langfuse_prompt_placeholders_cover_initial_agent_routes() -> None:
    prompt_names = {path.stem for path in (LANGFUSE_DIR / "init" / "prompts").glob("*.md")}

    assert prompt_names == {
        "education-extract",
        "greeting-draft",
        "guardrail",
        "intent-classify",
        "reply-draft",
        "resume-screening",
    }


def test_langfuse_helm_defaults_wire_web_worker_and_clickhouse() -> None:
    values = cast(dict[str, Any], yaml.safe_load(HELM_VALUES.read_text(encoding="utf-8")))

    assert values["web"]["replicaCount"] == 2
    assert values["worker"]["replicaCount"] == 2
    assert values["clickhouse"]["enabled"] is True
    assert values["externalSecret"]["dataFrom"] == [{"extract": {"key": "findpeople/dev/langfuse"}}]
