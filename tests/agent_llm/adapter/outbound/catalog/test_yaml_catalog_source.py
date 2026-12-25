from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from agent_llm.adapter.outbound.catalog import YamlCatalogSource
from agent_llm.domain.exception import InvalidCatalog
from agent_llm.domain.model import ReasoningEffort, TemplateSwitch, ThinkingLevel

CATALOG = Path(__file__).parents[5] / "config" / "catalog.yml"

MINIMAL = {
    "providers": {
        "groq": {
            "route": "groq",
            "key_env": "GROQ_API_KEY",
            "timeout_seconds": 40,
            "thinking": {"style": "effort"},
        }
    },
    "models": [
        {
            "provider": "groq",
            "id": "openai/gpt-oss-20b",
            "thinking": {"style": "effort", "when_off": "low"},
        },
        {"provider": "groq", "id": "qwen/qwen3.8-27b"},
    ],
    "fallbacks": ["groq/qwen3.8-27b"],
}


def _source(tmp_path: Path, document: dict) -> YamlCatalogSource:
    path = tmp_path / "catalog.yml"
    path.write_text(yaml.safe_dump(document))
    return YamlCatalogSource(path)


def test_the_shipped_catalog_loads_with_its_default_first() -> None:
    catalog = YamlCatalogSource(CATALOG).load()

    assert catalog.default.name == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert catalog.models[-1].name == "local/qwen3.5-0.8b"
    assert [group.name for group in catalog.speech] == ["whisper", "voice"]


def test_the_shipped_catalog_knows_how_each_provider_thinks() -> None:
    catalog = YamlCatalogSource(CATALOG).load()

    assert catalog.model("nvidia/inkling-2-mini").thinking == TemplateSwitch()
    assert catalog.model("groq/gpt-oss-120b").thinking == ReasoningEffort(ThinkingLevel.LOW)
    assert catalog.model("google/gemini-3.6-flash").thinking == ReasoningEffort()
    assert catalog.model("local/qwen3.5-0.8b").thinking == TemplateSwitch()


def test_a_model_takes_its_providers_thinking_unless_it_names_its_own(tmp_path: Path) -> None:
    catalog = _source(tmp_path, MINIMAL).load()

    assert catalog.model("groq/gpt-oss-20b").thinking == ReasoningEffort(ThinkingLevel.LOW)
    assert catalog.model("groq/qwen3.8-27b").thinking == ReasoningEffort()
    assert catalog.fallbacks == (catalog.model("groq/qwen3.8-27b"),)


@pytest.mark.parametrize(
    "change",
    [
        {"models": [{"provider": "nobody", "id": "x"}]},
        {"fallbacks": ["groq/nothing"]},
    ],
)
def test_a_catalog_naming_what_it_lacks_is_refused(tmp_path: Path, change: dict) -> None:
    with pytest.raises(InvalidCatalog):
        _source(tmp_path, {**MINIMAL, **change}).load()


def test_an_unknown_key_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        _source(tmp_path, {**MINIMAL, "aliases": {}}).load()
