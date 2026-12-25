from pathlib import Path
from typing import Protocol

from agent_llm.domain.model import Catalog


class GatewayConfigSink(Protocol):
    def write(self, catalog: Catalog) -> Path: ...
