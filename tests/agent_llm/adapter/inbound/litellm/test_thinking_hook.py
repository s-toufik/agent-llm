import pytest
from fastapi import HTTPException
from litellm.types.utils import CallTypes

from agent_llm.adapter.inbound.litellm import ThinkingHook
from agent_llm.adapter.inbound.litellm.thinking_hook import shaped
from agent_llm.application.use_case import ShapeRequest
from agent_llm.domain.model import RequestShape
from tests.support import GPT_OSS, LIGHTNING, catalog

HOOK = ThinkingHook(ShapeRequest(catalog()))


async def test_an_unknown_level_is_a_bad_request() -> None:
    with pytest.raises(HTTPException) as refused:
        await HOOK.async_pre_call_hook(None, None, {"reasoning_effort": "max"}, "acompletion")

    assert refused.value.status_code == 400


async def test_other_calls_are_not_checked() -> None:
    data = {"reasoning_effort": "max"}

    assert await HOOK.async_pre_call_hook(None, None, data, "aspeech") is data


async def test_a_switch_model_gets_the_template_flag_and_no_effort() -> None:
    request = {"model": LIGHTNING.route, "reasoning_effort": "high", "extra_body": {"top_k": 5}}

    shaped_request = await HOOK.async_pre_call_deployment_hook(request, CallTypes.acompletion)

    assert shaped_request == {
        "model": LIGHTNING.route,
        "extra_body": {"top_k": 5, "chat_template_kwargs": {"enable_thinking": True}},
    }


async def test_an_effort_model_gets_its_off_level_when_none_is_asked() -> None:
    request = {"model": GPT_OSS.route}

    shaped_request = await HOOK.async_pre_call_deployment_hook(request, CallTypes.acompletion)

    assert shaped_request == {"model": GPT_OSS.route, "reasoning_effort": "low"}


@pytest.mark.parametrize(
    ("request_", "call_type"),
    [
        ({"model": "groq/whisper-large-v3-turbo"}, CallTypes.atranscription),
        ({"model": "groq/unknown"}, CallTypes.acompletion),
    ],
)
async def test_other_calls_and_routes_are_left_alone(request_, call_type) -> None:
    assert await HOOK.async_pre_call_deployment_hook(request_, call_type) is None


def test_shaping_keeps_the_callers_template_flags() -> None:
    request = {"extra_body": {"chat_template_kwargs": {"keep": 1}}}

    assert shaped(request, RequestShape(None, {"enable_thinking": False})) == {
        "extra_body": {"chat_template_kwargs": {"keep": 1, "enable_thinking": False}}
    }
