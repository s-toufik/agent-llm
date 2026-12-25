from agent_llm.domain.model import Catalog


class NameAnsweringModel:
    def __init__(self, catalog: Catalog) -> None:
        self._catalog = catalog

    def __call__(self, route: str) -> str | None:
        model = self._catalog.chat_model_at(route)
        return None if model is None else model.name
