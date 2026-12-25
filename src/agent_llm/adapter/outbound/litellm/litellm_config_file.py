from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from agent_llm.domain.model import Catalog, Model

CHAT = "chat"
DEFAULT_ALIAS = "default"
NO_KEY = "none"


@dataclass(frozen=True, slots=True)
class LiteLlmSettings:
    master_key_env: str
    callbacks: tuple[str, ...]
    spend_logs_retention: str


class LiteLlmConfigFile:
    def __init__(self, path: Path, settings: LiteLlmSettings) -> None:
        self._path = path
        self._settings = settings

    def write(self, catalog: Catalog) -> Path:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(yaml.safe_dump(self.document(catalog), sort_keys=False))
        return self._path

    def document(self, catalog: Catalog) -> dict[str, Any]:
        chat = [
            _deployment(model.name, link, order, CHAT)
            for model in catalog.models
            for order, link in enumerate(catalog.chain(model), start=1)
        ]
        speech = [
            _deployment(group.name, link, order, group.mode.value)
            for group in catalog.speech
            for order, link in enumerate(group.chain, start=1)
        ]
        return {
            "model_list": chat + speech,
            "litellm_settings": {
                "drop_params": True,
                "callbacks": list(self._settings.callbacks),
                "require_auth_for_metrics_endpoint": False,
            },
            "router_settings": {
                "num_retries": 0,
                "allowed_fails": catalog.routing.allowed_fails,
                "cooldown_time": catalog.routing.cooldown_seconds,
                "model_group_alias": {
                    DEFAULT_ALIAS: {"model": catalog.default.name, "hidden": True},
                },
            },
            "general_settings": {
                "master_key": f"os.environ/{self._settings.master_key_env}",
                "store_prompts_in_spend_logs": False,
                "maximum_spend_logs_retention_period": self._settings.spend_logs_retention,
            },
        }


def _deployment(name: str, model: Model, order: int, mode: str) -> dict[str, Any]:
    provider = model.provider
    params: dict[str, Any] = {"model": model.route}
    if provider.api_base:
        params["api_base"] = provider.api_base
    params["api_key"] = f"os.environ/{provider.key_env}" if provider.key_env else NO_KEY
    params["timeout"] = provider.timeout_seconds
    params["order"] = order
    return {"model_name": name, "litellm_params": params, "model_info": {"mode": mode}}
