from pathlib import Path

from agent_llm.application.port.outbound import CatalogSource, GatewayConfigSink


class RenderGatewayConfig:
    def __init__(self, source: CatalogSource, sink: GatewayConfigSink) -> None:
        self._source = source
        self._sink = sink

    def __call__(self) -> Path:
        return self._sink.write(self._source.load())
