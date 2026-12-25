from types import SimpleNamespace

from agent_llm.adapter.inbound.litellm import AnsweredByHook
from agent_llm.application.use_case import NameAnsweringModel
from tests.support import LIGHTNING, catalog

HOOK = AnsweredByHook(NameAnsweringModel(catalog()))


def _deployment(route: str) -> SimpleNamespace:
    return SimpleNamespace(litellm_params=SimpleNamespace(model=route))


async def test_the_answer_names_the_model_that_answered() -> None:
    headers = await HOOK.async_post_call_response_headers_hook(
        {"model": "groq/gpt-oss-20b", "deployment": _deployment(LIGHTNING.route)}, None, object()
    )

    assert headers == {"x-agent-llm-model": LIGHTNING.name}


async def test_a_failed_call_names_no_model() -> None:
    headers = await HOOK.async_post_call_response_headers_hook(
        {"deployment": _deployment(LIGHTNING.route)}, None, None
    )

    assert headers is None


async def test_an_unknown_or_missing_deployment_adds_no_header() -> None:
    unknown = await HOOK.async_post_call_response_headers_hook(
        {"deployment": _deployment("groq/whisper-large-v3-turbo")}, None, object()
    )
    missing = await HOOK.async_post_call_response_headers_hook({}, None, object())

    assert unknown is None
    assert missing is None
