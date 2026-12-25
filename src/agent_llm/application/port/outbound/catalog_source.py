from typing import Protocol

from agent_llm.domain.model import Catalog


class CatalogSource(Protocol):
    def load(self) -> Catalog: ...
