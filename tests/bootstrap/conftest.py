import shutil
from pathlib import Path

import pytest
import yaml

from bootstrap.configuration import ProcessSettings

CONFIG = Path(__file__).parents[2] / "config"


@pytest.fixture
def settings(tmp_path: Path) -> ProcessSettings:
    directory = tmp_path / "config"
    directory.mkdir()
    shutil.copy(CONFIG / "catalog.yml", directory / "catalog.yml")
    document = yaml.safe_load((CONFIG / "deploy.yml").read_text())
    document["litellm"]["config"] = str(tmp_path / "litellm" / "litellm.yaml")
    (directory / "test.yml").write_text(yaml.safe_dump(document))
    return ProcessSettings("test", directory)
