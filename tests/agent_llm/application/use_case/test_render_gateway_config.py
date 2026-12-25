from pathlib import Path

from agent_llm.application.use_case import RenderGatewayConfig
from agent_llm.domain.model import Catalog
from tests.support import catalog


class _Source:
    def load(self) -> Catalog:
        return catalog()


class _Sink:
    def __init__(self) -> None:
        self.written: list[Catalog] = []

    def write(self, written: Catalog) -> Path:
        self.written.append(written)
        return Path("/tmp/litellm.yaml")


def test_the_catalog_is_written_where_litellm_reads_it() -> None:
    sink = _Sink()

    assert RenderGatewayConfig(_Source(), sink)() == Path("/tmp/litellm.yaml")
    assert sink.written == [catalog()]
