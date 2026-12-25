from typing import Any

from fastapi import HTTPException
from litellm.integrations.custom_logger import CustomLogger
from litellm.types.utils import CallTypes

from agent_llm.application.port.inbound import ShapeRequestPort
from agent_llm.domain.exception import UnknownThinking
from agent_llm.domain.model import RequestShape

REASONING_EFFORT = "reasoning_effort"
EXTRA_BODY = "extra_body"
TEMPLATE_KWARGS = "chat_template_kwargs"
CHAT_CALLS = frozenset({CallTypes.completion, CallTypes.acompletion})
CHAT_CALL_NAMES = frozenset(call.value for call in CHAT_CALLS)


class ThinkingHook(CustomLogger):
    def __init__(self, shape: ShapeRequestPort) -> None:
        super().__init__()
        self._shape = shape

    async def async_pre_call_hook(
        self, user_api_key_dict: Any, cache: Any, data: dict, call_type: Any
    ) -> dict:
        if str(getattr(call_type, "value", call_type)) in CHAT_CALL_NAMES:
            try:
                self._shape.level(data.get(REASONING_EFFORT))
            except UnknownThinking as error:
                raise HTTPException(status_code=400, detail=str(error)) from error
        return data

    async def async_pre_call_deployment_hook(
        self, kwargs: dict[str, Any], call_type: CallTypes | None
    ) -> dict[str, Any] | None:
        if call_type not in CHAT_CALLS:
            return None
        shape = self._shape(str(kwargs.get("model", "")), kwargs.get(REASONING_EFFORT))
        if shape is None:
            return None
        return shaped(kwargs, shape)


def shaped(kwargs: dict[str, Any], shape: RequestShape) -> dict[str, Any]:
    request = dict(kwargs)
    if shape.reasoning_effort is None:
        request.pop(REASONING_EFFORT, None)
    else:
        request[REASONING_EFFORT] = shape.reasoning_effort
    if shape.template_kwargs:
        extra = dict(request.get(EXTRA_BODY) or {})
        extra[TEMPLATE_KWARGS] = {**(extra.get(TEMPLATE_KWARGS) or {}), **shape.template_kwargs}
        request[EXTRA_BODY] = extra
    return request
