import pytest

from agent_llm.application.use_case import ShapeRequest
from agent_llm.domain.exception import UnknownThinking
from agent_llm.domain.model import RequestShape, ThinkingLevel
from tests.support import GPT_OSS, LIGHTNING, QWEN, catalog


@pytest.mark.parametrize("requested", [None, "", "none"])
def test_no_level_means_no_thinking(requested: object) -> None:
    assert ShapeRequest(catalog()).level(requested) is ThinkingLevel.NONE


def test_an_unknown_level_is_refused() -> None:
    with pytest.raises(UnknownThinking, match="'max' is not one of none, low, medium, high"):
        ShapeRequest(catalog()).level("max")


@pytest.mark.parametrize(
    ("route", "requested", "shape"),
    [
        (LIGHTNING.route, None, RequestShape(None, {"enable_thinking": False})),
        (LIGHTNING.route, "high", RequestShape(None, {"enable_thinking": True})),
        (GPT_OSS.route, None, RequestShape("low")),
        (GPT_OSS.route, "medium", RequestShape("medium")),
        (QWEN.route, "none", RequestShape("none")),
    ],
)
def test_each_model_gets_the_thinking_its_provider_understands(route, requested, shape) -> None:
    assert ShapeRequest(catalog())(route, requested) == shape


def test_a_route_outside_the_chat_models_is_left_alone() -> None:
    assert ShapeRequest(catalog())("groq/whisper-large-v3-turbo", "high") is None
