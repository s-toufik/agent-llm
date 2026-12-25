from abc import ABC, abstractmethod
from dataclasses import dataclass

from agent_llm.domain.exception.invalid_catalog import InvalidCatalog
from agent_llm.domain.model.request_shape import RequestShape
from agent_llm.domain.model.thinking_level import ThinkingLevel

ENABLE_THINKING = "enable_thinking"


class ThinkingStyle(ABC):
    @abstractmethod
    def shape(self, level: ThinkingLevel) -> RequestShape: ...


@dataclass(frozen=True, slots=True)
class TemplateSwitch(ThinkingStyle):
    def shape(self, level: ThinkingLevel) -> RequestShape:
        return RequestShape(reasoning_effort=None, template_kwargs={ENABLE_THINKING: level.wanted})


@dataclass(frozen=True, slots=True)
class ReasoningEffort(ThinkingStyle):
    when_off: ThinkingLevel = ThinkingLevel.NONE

    def __post_init__(self) -> None:
        if self.when_off is ThinkingLevel.HIGH:
            raise InvalidCatalog("thinking off can't be the highest level")

    def shape(self, level: ThinkingLevel) -> RequestShape:
        return RequestShape(reasoning_effort=(level if level.wanted else self.when_off).value)
