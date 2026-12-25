from dataclasses import dataclass

from agent_llm.domain.exception.invalid_catalog import InvalidCatalog
from agent_llm.domain.model.thinking_style import ThinkingStyle


@dataclass(frozen=True, slots=True)
class Provider:
    name: str
    route: str
    key_env: str | None
    api_base: str | None
    timeout_seconds: float
    thinking: ThinkingStyle

    def __post_init__(self) -> None:
        if not self.name or "/" in self.name:
            raise InvalidCatalog(f"provider name {self.name!r} must be one word")
        if not self.route:
            raise InvalidCatalog(f"provider {self.name} has no route")
        if self.timeout_seconds <= 0:
            raise InvalidCatalog(f"provider {self.name} needs a positive timeout")
