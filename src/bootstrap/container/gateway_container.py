import os
from functools import cached_property
from typing import Self

import httpx

from agent_llm.adapter.inbound.litellm import AnsweredByHook, ThinkingHook
from agent_llm.adapter.outbound.catalog import YamlCatalogSource
from agent_llm.adapter.outbound.litellm import LiteLlmClientKeys, LiteLlmConfigFile, LiteLlmSettings
from agent_llm.application.use_case import (
    NameAnsweringModel,
    ReconcileClients,
    RenderGatewayConfig,
    ShapeRequest,
)
from agent_llm.domain.model import Catalog, Client
from bootstrap.configuration import GatewayConfiguration, ProcessSettings
from bootstrap.constant import ANSWERED_BY_HOOK, PROMETHEUS, THINKING_HOOK


class GatewayContainer:
    def __init__(self, settings: ProcessSettings) -> None:
        self._settings = settings

    @classmethod
    def from_environment(cls) -> Self:
        return cls(ProcessSettings.from_environment())

    @cached_property
    def configuration(self) -> GatewayConfiguration:
        return GatewayConfiguration.load(self._settings)

    @cached_property
    def catalog_source(self) -> YamlCatalogSource:
        return YamlCatalogSource(self.configuration.catalog)

    @cached_property
    def catalog(self) -> Catalog:
        return self.catalog_source.load()

    @cached_property
    def render_gateway_config(self) -> RenderGatewayConfig:
        litellm = self.configuration.litellm
        settings = LiteLlmSettings(
            master_key_env=litellm.master_key_env,
            callbacks=(PROMETHEUS, THINKING_HOOK, ANSWERED_BY_HOOK),
            spend_logs_retention=litellm.spend_logs_retention,
        )
        return RenderGatewayConfig(self.catalog_source, LiteLlmConfigFile(litellm.config, settings))

    @cached_property
    def shape_request(self) -> ShapeRequest:
        return ShapeRequest(self.catalog)

    @cached_property
    def thinking_hook(self) -> ThinkingHook:
        return ThinkingHook(self.shape_request)

    @cached_property
    def name_answering_model(self) -> NameAnsweringModel:
        return NameAnsweringModel(self.catalog)

    @cached_property
    def answered_by_hook(self) -> AnsweredByHook:
        return AnsweredByHook(self.name_answering_model)

    def launch_command(self) -> list[str]:
        litellm = self.configuration.litellm
        return [
            *litellm.launcher,
            "--config",
            str(litellm.config),
            "--port",
            str(litellm.port),
            "--num_workers",
            str(litellm.workers),
        ]

    def clients(self) -> tuple[Client, ...]:
        return tuple(
            Client(entry.alias, _required(entry.key_env))
            for entry in self.configuration.clients.keys
        )

    def reconcile_clients(self, http: httpx.AsyncClient) -> ReconcileClients:
        master_key = _required(self.configuration.litellm.master_key_env)
        return ReconcileClients(self.clients(), LiteLlmClientKeys(http, master_key))


def _required(name: str) -> str:
    value = os.getenv(name, "")
    if not value:
        raise KeyError(f"{name} is not set")
    return value
