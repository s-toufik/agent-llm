import secrets
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from agent_llm.adapter.outbound.litellm import LiteLlmConfigFile, LiteLlmSettings
from tests.agent_llm.adapter.inbound.litellm.fake_provider import (
    BASES,
    FAILING,
    SERVING,
    fallback_catalog,
    running,
)

HOOK = "tests.agent_llm.adapter.inbound.litellm.proxy_hooks.answered_by"
ASKED = f"{FAILING}/{FAILING}-model"
ANSWERED = f"{SERVING}/{SERVING}-model"


@pytest.fixture(scope="module")
def proxy(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[TestClient, str]]:
    monkeypatch = pytest.MonkeyPatch()
    key = f"sk-{secrets.token_hex(24)}"
    with running():
        monkeypatch.setenv("FAKE_FAILING_URL", BASES[FAILING])
        monkeypatch.setenv("FAKE_SERVING_URL", BASES[SERVING])
        monkeypatch.setenv("LITELLM_MASTER_KEY", key)
        config: Path = tmp_path_factory.mktemp("gateway") / "litellm.yml"
        settings = LiteLlmSettings("LITELLM_MASTER_KEY", (HOOK,), "1d")
        LiteLlmConfigFile(config, settings).write(fallback_catalog(FAILING, SERVING))
        monkeypatch.setenv("CONFIG_FILE_PATH", str(config))
        from litellm.proxy.proxy_server import app

        with TestClient(app) as client:
            yield client, key
    monkeypatch.undo()


def _answered_by(proxy: tuple[TestClient, str], stream: bool) -> str | None:
    client, key = proxy
    response = client.post(
        "/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}"},
        json={"model": ASKED, "stream": stream, "messages": [{"role": "user", "content": "hi"}]},
    )
    assert response.status_code == 200, response.text
    return response.headers.get("x-agent-llm-model")


def test_a_fallback_answer_names_the_fallback(proxy) -> None:
    assert _answered_by(proxy, stream=False) == ANSWERED


def test_a_streamed_fallback_answer_names_the_fallback(proxy) -> None:
    assert _answered_by(proxy, stream=True) == ANSWERED
