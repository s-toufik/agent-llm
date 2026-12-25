import pytest
import yaml

from bootstrap.configuration import ProcessSettings
from bootstrap.constant import ANSWERED_BY_HOOK, PROMETHEUS, THINKING_HOOK
from bootstrap.container import GatewayContainer


def test_the_gateway_renders_its_catalog_with_the_hooks(settings: ProcessSettings) -> None:
    path = GatewayContainer(settings).render_gateway_config()

    document = yaml.safe_load(path.read_text())
    assert document["litellm_settings"]["callbacks"] == [
        PROMETHEUS,
        THINKING_HOOK,
        ANSWERED_BY_HOOK,
    ]
    assert document["router_settings"]["model_group_alias"]["default"]["model"] == (
        "nvidia/nemotron-3.5-lightning-30b-a3b"
    )


def test_the_gateway_starts_litellm_on_the_rendered_file(settings: ProcessSettings) -> None:
    container = GatewayContainer(settings)

    assert container.launch_command() == [
        "/app/docker-entrypoint.sh",
        "proxy",
        "--config",
        str(container.configuration.litellm.config),
        "--port",
        "4000",
        "--num_workers",
        "1",
    ]


def test_every_client_needs_its_key(
    settings: ProcessSettings, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("LLM_KEY_AGENTS", "sk-agents")
    monkeypatch.delenv("LLM_KEY_OPEN_WEBUI", raising=False)

    with pytest.raises(KeyError, match="LLM_KEY_OPEN_WEBUI"):
        GatewayContainer(settings).clients()


def test_the_hook_shapes_with_the_shipped_catalog(settings: ProcessSettings) -> None:
    shape = GatewayContainer(settings).shape_request("groq/openai/gpt-oss-120b", None)

    assert shape is not None and shape.reasoning_effort == "low"
