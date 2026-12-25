import pytest

from agent_llm.domain.exception import InvalidCatalog
from agent_llm.domain.model import SpeechGroup, SpeechMode
from tests.support import GPT_OSS, LIGHTNING, QWEN, SMALL, catalog


def test_the_first_model_is_the_default() -> None:
    assert catalog().default is LIGHTNING


def test_a_chain_tries_the_model_then_the_fallbacks_it_isnt() -> None:
    assert catalog().chain(GPT_OSS) == (GPT_OSS, LIGHTNING, SMALL)
    assert catalog().chain(SMALL) == (SMALL, LIGHTNING)


def test_a_chat_model_is_found_by_its_route() -> None:
    assert catalog().chat_model_at("groq/qwen/qwen3.8-27b") is QWEN
    assert catalog().chat_model_at("groq/whisper-large-v3-turbo") is None


def test_a_model_is_found_by_its_name() -> None:
    assert catalog().model("groq/gpt-oss-20b") is GPT_OSS
    with pytest.raises(InvalidCatalog):
        catalog().model("groq/nothing")


@pytest.mark.parametrize(
    "changes",
    [
        {"models": ()},
        {"models": (LIGHTNING, LIGHTNING)},
        {"models": (GPT_OSS,), "fallbacks": (LIGHTNING,)},
        {"speech": (SpeechGroup("groq/gpt-oss-20b", SpeechMode.SPEECH, (GPT_OSS,)),)},
    ],
)
def test_a_catalog_refuses_what_it_couldnt_route(changes) -> None:
    with pytest.raises(InvalidCatalog):
        catalog(**changes)


def test_a_speech_group_needs_a_model() -> None:
    with pytest.raises(InvalidCatalog):
        SpeechGroup("voice", SpeechMode.SPEECH, ())
