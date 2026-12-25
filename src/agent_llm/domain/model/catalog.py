from dataclasses import dataclass

from agent_llm.domain.exception.invalid_catalog import InvalidCatalog
from agent_llm.domain.model.model import Model
from agent_llm.domain.model.routing_policy import RoutingPolicy
from agent_llm.domain.model.speech_group import SpeechGroup


@dataclass(frozen=True, slots=True)
class Catalog:
    models: tuple[Model, ...]
    fallbacks: tuple[Model, ...]
    speech: tuple[SpeechGroup, ...]
    routing: RoutingPolicy

    def __post_init__(self) -> None:
        if not self.models:
            raise InvalidCatalog("the catalog has no model")
        names = [model.name for model in self.models] + [group.name for group in self.speech]
        twice = sorted({name for name in names if names.count(name) > 1})
        if twice:
            raise InvalidCatalog(f"two entries share a name: {', '.join(twice)}")
        strangers = [model.name for model in self.fallbacks if model not in self.models]
        if strangers:
            raise InvalidCatalog(f"fallbacks must be catalog models: {', '.join(strangers)}")

    @property
    def default(self) -> Model:
        return self.models[0]

    def chain(self, model: Model) -> tuple[Model, ...]:
        return (model, *(fallback for fallback in self.fallbacks if fallback != model))

    def model(self, name: str) -> Model:
        for model in self.models:
            if model.name == name:
                return model
        raise InvalidCatalog(f"no model is named {name}")

    def chat_model_at(self, route: str) -> Model | None:
        for model in self.models:
            if model.route == route:
                return model
        return None
