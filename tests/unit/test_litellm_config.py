from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import yaml

ROOT_DIR = Path(__file__).resolve().parents[2]
PLATFORM_CONFIG = ROOT_DIR / "platform" / "litellm-config" / "config.yaml"
SERVICE_CONFIG = ROOT_DIR / "services" / "llm-gateway" / "config.yaml"
COMPOSE_CONFIG = ROOT_DIR / "docker-compose.dev.yml"


def test_service_gateway_config_matches_platform_config() -> None:
    assert SERVICE_CONFIG.read_text(encoding="utf-8") == PLATFORM_CONFIG.read_text(encoding="utf-8")


def test_litellm_config_declares_required_model_routes() -> None:
    config = _load_config()
    route_models = {
        entry["model_name"]: entry["litellm_params"]["model"] for entry in config["model_list"]
    }

    assert route_models == {
        "resume-screening": "dashscope/qwen-plus",
        "greeting-draft": "dashscope/qwen-max",
        "reply-draft": "dashscope/qwen-max",
        "intent-classify": "dashscope/qwen-turbo",
        "education-extract": "dashscope/qwen-plus",
        "guardrail": "dashscope/qwen-turbo",
        "embedding": "openai/text-embedding-v3",
        "deepseek-chat": "deepseek/deepseek-chat",
    }


def test_litellm_config_keeps_routing_observability_and_cache_boundaries() -> None:
    config = _load_config()

    assert config["router_settings"]["fallbacks"] == [
        {"resume-screening": ["reply-draft", "deepseek-chat"]}
    ]
    assert config["litellm_settings"]["callbacks"] == ["langfuse_otel"]
    assert config["litellm_settings"]["turn_off_message_logging"] is True
    assert config["litellm_settings"]["cache_params"]["type"] == "redis"
    assert config["litellm_settings"]["cache_params"]["namespace"] == "llm:cache:"
    assert config["general_settings"]["master_key"] == "os.environ/LITELLM_MASTER_KEY"
    assert config["general_settings"]["forward_client_headers_to_llm_api"] is False


def test_local_compose_wires_litellm_to_redis_and_provider_env() -> None:
    config = cast(dict[str, Any], yaml.safe_load(COMPOSE_CONFIG.read_text(encoding="utf-8")))
    services = config["services"]
    litellm = services["litellm"]

    assert "redis" in services
    assert litellm["depends_on"] == {"redis": {"condition": "service_healthy"}}
    assert litellm["ports"] == ["4000:4000"]
    assert litellm["environment"]["REDIS_HOST"] == "redis"
    assert "DASHSCOPE_API_KEY" in litellm["environment"]
    assert "DEEPSEEK_API_KEY" in litellm["environment"]
    assert "LANGFUSE_OTEL_HOST" in litellm["environment"]


def _load_config() -> dict[str, Any]:
    return cast(dict[str, Any], yaml.safe_load(PLATFORM_CONFIG.read_text(encoding="utf-8")))
