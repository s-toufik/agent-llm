from pathlib import Path

import yaml

from agent_llm.adapter.outbound.catalog.catalog_mapper import CatalogMapper
from agent_llm.adapter.outbound.catalog.catalog_schema import CatalogSchema
from agent_llm.domain.model import Catalog


class YamlCatalogSource:
    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> Catalog:
        document = yaml.safe_load(self._path.read_text())
        return CatalogMapper(CatalogSchema.model_validate(document)).catalog()
