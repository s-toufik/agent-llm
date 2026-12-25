from dataclasses import dataclass

from agent_llm.domain.exception.invalid_catalog import InvalidCatalog


@dataclass(frozen=True, slots=True)
class RoutingPolicy:
    cooldown_seconds: int
    allowed_fails: int

    def __post_init__(self) -> None:
        if self.cooldown_seconds < 0 or self.allowed_fails < 0:
            raise InvalidCatalog("the cooldown and the allowed fails can't be negative")
