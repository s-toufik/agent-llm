from typing import Protocol

from agent_llm.domain.model import RequestShape, ThinkingLevel


class ShapeRequestPort(Protocol):
    def level(self, requested: object) -> ThinkingLevel: ...

    def __call__(self, route: str, requested: object) -> RequestShape | None: ...
