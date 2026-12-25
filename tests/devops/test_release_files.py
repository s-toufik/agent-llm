import re
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).parents[2]


def test_the_image_runs_the_litellm_the_project_is_tested_with() -> None:
    dockerfile = (ROOT / "devops" / "docker" / "Dockerfile").read_text()
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    image = re.search(r"^FROM ghcr\.io/berriai/litellm:v([0-9.]+)@sha256:", dockerfile, re.M)
    pins = [pin for pin in pyproject["project"]["dependencies"] if pin.startswith("litellm")]

    assert image is not None
    assert pins == [f"litellm[proxy]=={image.group(1)}"]


def test_every_key_the_gateway_reads_comes_from_a_secret() -> None:
    values = yaml.safe_load((ROOT / "devops" / "helm" / "values.yml").read_text())
    deploy = yaml.safe_load((ROOT / "config" / "deploy.yml").read_text())
    catalog = yaml.safe_load((ROOT / "config" / "catalog.yml").read_text())
    needed = {deploy["litellm"]["master_key_env"], "UI_PASSWORD"}
    needed |= {entry["key_env"] for entry in deploy["clients"]["keys"]}
    needed |= {entry["key_env"] for entry in catalog["providers"].values() if "key_env" in entry}

    assert set(values["secretEnv"]) == needed
