import httpx
import pytest

from agent_llm.application.port.outbound import KeyChange
from bootstrap.application.clients_application import reconcile_clients
from bootstrap.configuration import ProcessSettings
from bootstrap.container import GatewayContainer


async def test_each_client_key_is_kept_or_created(
    settings: ProcessSettings, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("LITELLM_MASTER_KEY", "sk-master")
    monkeypatch.setenv("LLM_KEY_AGENTS", "sk-agents")
    monkeypatch.setenv("LLM_KEY_OPEN_WEBUI", "sk-open-webui")
    hosts: set[str] = set()

    def handler(request: httpx.Request) -> httpx.Response:
        hosts.add(request.url.host)
        known = request.url.params.get("key") == "sk-agents"
        return httpx.Response(200 if known or request.url.path != "/key/info" else 404, json={})

    changes = await reconcile_clients(GatewayContainer(settings), httpx.MockTransport(handler))

    assert changes == {"agents": KeyChange.KEPT, "open-webui": KeyChange.CREATED}
    assert hosts == {"agent-llm.apps.svc"}
