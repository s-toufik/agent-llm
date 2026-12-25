from dataclasses import dataclass

from agent_llm.domain.exception.invalid_catalog import InvalidCatalog
from agent_llm.domain.model.provider import Provider
from agent_llm.domain.model.thinking_style import ThinkingStyle


@dataclass(frozen=True, slots=True)
class Model:
    provider: Provider
    id: str
    thinking: ThinkingStyle

    def __post_init__(self) -> None:
        if not self.id.strip() or self.id.endswith("/"):
            raise InvalidCatalog(f"provider {self.provider.name} has a model without an id")

    @property
    def name(self) -> str:
        return f"{self.provider.name}/{self.id.rsplit('/', 1)[-1]}"

    @property
    def route(self) -> str:
        return f"{self.provider.route}/{self.id}"
