import pytest

from bootstrap.application import gateway_application
from bootstrap.configuration import ProcessSettings
from bootstrap.container import GatewayContainer


def test_the_gateway_renders_then_becomes_litellm(
    settings: ProcessSettings, monkeypatch: pytest.MonkeyPatch
) -> None:
    started: list[list[str]] = []
    monkeypatch.setattr(
        gateway_application.os, "execvp", lambda file, args: started.append([file, *args[1:]])
    )
    container = GatewayContainer(settings)

    gateway_application.main(container)

    assert container.configuration.litellm.config.is_file()
    assert started == [["/app/docker-entrypoint.sh", *container.launch_command()[1:]]]
