from agent_llm.application.port.outbound import KeyChange
from agent_llm.application.use_case import ReconcileClients
from agent_llm.domain.model import Client


class _Keys:
    def __init__(self) -> None:
        self.ensured: list[str] = []

    async def ensure(self, client: Client) -> KeyChange:
        self.ensured.append(client.alias)
        return KeyChange.KEPT if client.alias == "agents" else KeyChange.CREATED


async def test_every_client_gets_its_key() -> None:
    keys = _Keys()
    clients = (Client("agents", "sk-a"), Client("open-webui", "sk-b"))

    changes = await ReconcileClients(clients, keys)()

    assert changes == {"agents": KeyChange.KEPT, "open-webui": KeyChange.CREATED}
    assert keys.ensured == ["agents", "open-webui"]
