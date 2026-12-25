from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from agent_llm.domain.model import SpeechMode, ThinkingLevel


class _Schema(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ThinkingSchema(_Schema):
    style: Literal["switch", "effort"]
    when_off: ThinkingLevel = ThinkingLevel.NONE


class ProviderSchema(_Schema):
    route: str
    key_env: str | None = None
    api_base: str | None = None
    timeout_seconds: float = Field(gt=0)
    thinking: ThinkingSchema


class ModelSchema(_Schema):
    provider: str
    id: str
    thinking: ThinkingSchema | None = None


class SpeechSchema(_Schema):
    mode: SpeechMode
    chain: list[ModelSchema] = Field(min_length=1)


class RoutingSchema(_Schema):
    cooldown_seconds: int = Field(default=60, ge=0)
    allowed_fails: int = Field(default=1, ge=0)


class CatalogSchema(_Schema):
    providers: dict[str, ProviderSchema] = Field(min_length=1)
    models: list[ModelSchema] = Field(min_length=1)
    fallbacks: list[str] = Field(default_factory=list)
    speech: dict[str, SpeechSchema] = Field(default_factory=dict)
    routing: RoutingSchema = RoutingSchema()
