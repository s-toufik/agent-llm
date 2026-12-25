import pytest

from agent_llm.domain.exception import InvalidCatalog
from agent_llm.domain.model import Model
from tests.support import GPT_OSS, LIGHTNING, NVIDIA, SMALL


@pytest.mark.parametrize(
    ("model", "name", "route"),
    [
        (
            LIGHTNING,
            "nvidia/nemotron-3.5-lightning-30b-a3b",
            "nvidia_nim/nvidia/nemotron-3.5-lightning-30b-a3b",
        ),
        (GPT_OSS, "groq/gpt-oss-20b", "groq/openai/gpt-oss-20b"),
        (SMALL, "local/qwen3.5-0.8b", "openai/qwen3.5-0.8b"),
    ],
)
def test_a_model_is_named_by_its_provider_and_reached_by_its_route(model, name, route) -> None:
    assert (model.name, model.route) == (name, route)


@pytest.mark.parametrize("model_id", ["", "  ", "nvidia/"])
def test_a_model_needs_an_id(model_id: str) -> None:
    with pytest.raises(InvalidCatalog):
        Model(NVIDIA, model_id, NVIDIA.thinking)
