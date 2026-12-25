from agent_llm.adapter.outbound.catalog.catalog_schema import (
    CatalogSchema,
    ModelSchema,
    ProviderSchema,
    ThinkingSchema,
)
from agent_llm.domain.exception import InvalidCatalog
from agent_llm.domain.model import (
    Catalog,
    Model,
    Provider,
    ReasoningEffort,
    RoutingPolicy,
    SpeechGroup,
    TemplateSwitch,
    ThinkingStyle,
)


class CatalogMapper:
    def __init__(self, schema: CatalogSchema) -> None:
        self._schema = schema
        self._providers = {name: _provider(name, entry) for name, entry in schema.providers.items()}

    def catalog(self) -> Catalog:
        models = tuple(self._model(entry) for entry in self._schema.models)
        named = {model.name: model for model in models}
        unknown = [name for name in self._schema.fallbacks if name not in named]
        if unknown:
            raise InvalidCatalog(f"fallbacks must be catalog models: {', '.join(unknown)}")
        return Catalog(
            models=models,
            fallbacks=tuple(named[name] for name in self._schema.fallbacks),
            speech=tuple(
                SpeechGroup(name, entry.mode, tuple(self._model(link) for link in entry.chain))
                for name, entry in self._schema.speech.items()
            ),
            routing=RoutingPolicy(
                self._schema.routing.cooldown_seconds, self._schema.routing.allowed_fails
            ),
        )

    def _model(self, entry: ModelSchema) -> Model:
        provider = self._providers.get(entry.provider)
        if provider is None:
            raise InvalidCatalog(f"model {entry.id} names an unknown provider {entry.provider}")
        thinking = provider.thinking if entry.thinking is None else _thinking(entry.thinking)
        return Model(provider, entry.id, thinking)


def _provider(name: str, entry: ProviderSchema) -> Provider:
    return Provider(
        name=name,
        route=entry.route,
        key_env=entry.key_env,
        api_base=entry.api_base,
        timeout_seconds=entry.timeout_seconds,
        thinking=_thinking(entry.thinking),
    )


def _thinking(entry: ThinkingSchema) -> ThinkingStyle:
    if entry.style == "switch":
        return TemplateSwitch()
    return ReasoningEffort(entry.when_off)
