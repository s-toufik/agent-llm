from typing import Protocol

from agent_llm.application.port.outbound.client_keys import KeyChange


class ReconcileClientsPort(Protocol):
    async def __call__(self) -> dict[str, KeyChange]: ...
