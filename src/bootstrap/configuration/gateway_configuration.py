from pathlib import Path
from typing import Self

import yaml
from pydantic import BaseModel, ConfigDict, Field

from bootstrap.configuration.settings import ProcessSettings


class _Section(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class LiteLlmSection(_Section):
    config: Path
    launcher: list[str] = Field(min_length=1)
    port: int = Field(default=4000, gt=0)
    workers: int = Field(default=1, gt=0)
    master_key_env: str = "LITELLM_MASTER_KEY"
    spend_logs_retention: str = "30d"


class ClientEntry(_Section):
    alias: str
    key_env: str


class ClientsSection(_Section):
    gateway_url: str
    keys: list[ClientEntry] = Field(default_factory=list)


class GatewayConfiguration(_Section):
    catalog: Path
    litellm: LiteLlmSection
    clients: ClientsSection

    @classmethod
    def load(cls, settings: ProcessSettings) -> Self:
        document = yaml.safe_load(settings.configuration_file.read_text())
        configuration = cls.model_validate(document)
        return configuration.model_copy(
            update={"catalog": settings.configuration_directory / configuration.catalog}
        )
