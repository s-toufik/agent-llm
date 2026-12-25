import json

import httpx
import pytest

from agent_llm.adapter.outbound.litellm import LiteLlmClientKeys
from agent_llm.application.port.outbound import KeyChange
from agent_llm.domain.model import Client

CLIENT = Client("agents", "sk-agents")


def _keys(answers: dict[str, int], calls: list[tuple[str, dict]]) -> LiteLlmClientKeys:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer sk-master"
        body = json.loads(request.content) if request.content else dict(request.url.params)
        calls.append((request.url.path, body))
        return httpx.Response(answers.get(request.url.path, 200), json={})

    http = httpx.AsyncClient(base_url="http://gateway", transport=httpx.MockTransport(handler))
    return LiteLlmClientKeys(http, "sk-master")


async def test_a_known_key_is_kept() -> None:
    calls: list[tuple[str, dict]] = []

    assert await _keys({}, calls).ensure(CLIENT) is KeyChange.KEPT
    assert calls == [("/key/info", {"key": "sk-agents"})]


async def test_an_unknown_key_replaces_the_aliases_old_one() -> None:
    calls: list[tuple[str, dict]] = []

    assert await _keys({"/key/info": 404}, calls).ensure(CLIENT) is KeyChange.CREATED
    assert calls[1:] == [
        ("/key/delete", {"key_aliases": ["agents"]}),
        (
            "/key/generate",
            {"key": "sk-agents", "key_alias": "agents", "metadata": {"managed_by": "agent-llm"}},
        ),
    ]


async def test_a_gateway_that_cant_answer_raises() -> None:
    with pytest.raises(httpx.HTTPStatusError):
        await _keys({"/key/info": 503}, []).ensure(CLIENT)
