from agent_llm.domain.exception import UnknownThinking
from agent_llm.domain.model import Catalog, RequestShape, ThinkingLevel


class ShapeRequest:
    def __init__(self, catalog: Catalog) -> None:
        self._catalog = catalog

    def level(self, requested: object) -> ThinkingLevel:
        if requested is None or requested == "":
            return ThinkingLevel.NONE
        try:
            return ThinkingLevel(str(requested))
        except ValueError:
            raise UnknownThinking(requested, (level.value for level in ThinkingLevel)) from None

    def __call__(self, route: str, requested: object) -> RequestShape | None:
        model = self._catalog.chat_model_at(route)
        if model is None:
            return None
        return model.thinking.shape(self.level(requested))
