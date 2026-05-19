from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import yaml

ROOT_DIR = Path(__file__).resolve().parents[2]
COMPOSE_FILE = ROOT_DIR / "docker-compose.dev.yml"
TEMPORAL_HELM_VALUES = ROOT_DIR / "infra" / "temporal" / "helm-values.yaml"
TEMPORAL_BOOTSTRAP = ROOT_DIR / "infra" / "temporal" / "bootstrap.sh"


def test_local_compose_wires_temporal_server_and_ui_to_postgres() -> None:
    config = cast(dict[str, Any], yaml.safe_load(COMPOSE_FILE.read_text(encoding="utf-8")))
    services = config["services"]

    assert {"temporal", "temporal-ui"} <= set(services)
    assert services["temporal"]["depends_on"]["postgres"]["condition"] == "service_healthy"
    assert services["temporal"]["environment"]["DB"] == "postgres12"
    assert services["temporal"]["environment"]["POSTGRES_SEEDS"] == "postgres"
    assert services["temporal"]["environment"]["DBNAME"] == "temporal"
    assert services["temporal"]["environment"]["VISIBILITY_DBNAME"] == "temporal_visibility"
    assert services["temporal"]["ports"] == ["7233:7233"]
    assert services["temporal-ui"]["ports"] == ["8233:8080"]


def test_temporal_helm_values_use_polardb_postgres_and_recruit_namespace() -> None:
    values = cast(dict[str, Any], yaml.safe_load(TEMPORAL_HELM_VALUES.read_text(encoding="utf-8")))
    persistence = values["server"]["config"]["persistence"]

    assert values["findpeople"]["namespace"] == "recruit"
    assert persistence["defaultStore"] == "default"
    assert persistence["visibilityStore"] == "visibility"
    assert persistence["datastores"]["default"]["sql"]["pluginName"] == "postgres12"
    assert persistence["datastores"]["visibility"]["sql"]["pluginName"] == "postgres12"
    assert persistence["datastores"]["default"]["sql"]["existingSecret"] == "temporal-db-secret"
    assert values["web"]["enabled"] is True


def test_temporal_bootstrap_registers_expected_namespaces_with_retention() -> None:
    script = TEMPORAL_BOOTSTRAP.read_text(encoding="utf-8")

    assert "temporal operator namespace create recruit --retention 30d" in script
    assert "temporal operator namespace create recruit-dev --retention 30d" in script
