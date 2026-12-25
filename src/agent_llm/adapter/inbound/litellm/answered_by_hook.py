from typing import Any

from litellm.integrations.custom_logger import CustomLogger

from agent_llm.application.port.inbound import NameAnsweringModelPort

ANSWERED_BY = "x-agent-llm-model"
DEPLOYMENT = "deployment"


class AnsweredByHook(CustomLogger):
    def __init__(self, name: NameAnsweringModelPort) -> None:
        super().__init__()
        self._name = name

    async def async_post_call_response_headers_hook(
        self,
        data: dict[str, Any],
        user_api_key_dict: Any,
        response: Any,
        request_headers: dict[str, str] | None = None,
        litellm_call_info: dict[str, Any] | None = None,
    ) -> dict[str, str] | None:
        if response is None:
            return None
        route = deployment_route(data.get(DEPLOYMENT))
        name = self._name(route) if route else None
        return {ANSWERED_BY: name} if name else None


def deployment_route(deployment: Any) -> str | None:
    route = getattr(getattr(deployment, "litellm_params", None), "model", None)
    return route if isinstance(route, str) else None
