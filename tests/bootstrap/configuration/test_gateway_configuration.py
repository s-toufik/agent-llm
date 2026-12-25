from pathlib import Path

import pytest

from bootstrap.configuration import GatewayConfiguration, ProcessSettings

CONFIG = Path(__file__).parents[3] / "config"


@pytest.mark.parametrize("environment", ["debug", "deploy"])
def test_each_environment_loads_and_finds_its_catalog(environment: str) -> None:
    configuration = GatewayConfiguration.load(ProcessSettings(environment, CONFIG))

    assert configuration.catalog == CONFIG / "catalog.yml"
    assert [entry.alias for entry in configuration.clients.keys] == ["agents", "open-webui"]


def test_the_environment_picks_the_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "deploy")
    monkeypatch.setenv("CONFIGURATION_DIR", str(CONFIG))

    assert ProcessSettings.from_environment().configuration_file == CONFIG / "deploy.yml"
