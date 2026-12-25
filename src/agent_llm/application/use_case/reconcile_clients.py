from agent_llm.application.port.outbound import ClientKeys, KeyChange
from agent_llm.domain.model import Client


class ReconcileClients:
    def __init__(self, clients: tuple[Client, ...], keys: ClientKeys) -> None:
        self._clients = clients
        self._keys = keys

    async def __call__(self) -> dict[str, KeyChange]:
        return {client.alias: await self._keys.ensure(client) for client in self._clients}
