import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import litellm
import pytest
from litellm import Router

from agent_llm.adapter.inbound.litellm import ThinkingHook
from agent_llm.application.use_case import ShapeRequest
from agent_llm.domain.model import (
    Catalog,
    Model,
    Provider,
    ReasoningEffort,
    RoutingPolicy,
    TemplateSwitch,
    ThinkingLevel,
)

ANSWER = {
    "id": "1",
    "object": "chat.completion",
    "created": 0,
    "model": "m",
    "choices": [
        {"index": 0, "message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}
    ],
    "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
}


class _Provider(BaseHTTPRequestHandler):
    bodies: list[dict] = []

    def do_POST(self) -> None:
        length = int(self.headers["Content-Length"])
        _Provider.bodies.append(json.loads(self.rfile.read(length)))
        payload = json.dumps(ANSWER).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args: object) -> None:
        return


@pytest.fixture
def provider() -> Iterator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Provider)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    _Provider.bodies = []
    yield f"http://127.0.0.1:{server.server_address[1]}/v1"
    server.shutdown()


@pytest.fixture
def router(provider: str) -> Iterator[Router]:
    switch = Provider("switch", "openai", None, provider, 10, TemplateSwitch())
    effort = Provider("effort", "openai", None, provider, 10, ReasoningEffort())
    catalog = Catalog(
        models=(
            Model(switch, "nemotron", switch.thinking),
            Model(effort, "gpt-oss", ReasoningEffort(ThinkingLevel.LOW)),
        ),
        fallbacks=(),
        speech=(),
        routing=RoutingPolicy(0, 0),
    )
    previous = litellm.callbacks
    litellm.callbacks = [ThinkingHook(ShapeRequest(catalog))]
    yield Router(
        model_list=[
            {
                "model_name": model.name,
                "litellm_params": {"model": model.route, "api_base": provider, "api_key": "none"},
            }
            for model in catalog.models
        ]
    )
    litellm.callbacks = previous


@pytest.mark.parametrize(
    ("model", "requested", "sent"),
    [
        ("switch/nemotron", None, {"chat_template_kwargs": {"enable_thinking": False}}),
        ("switch/nemotron", "high", {"chat_template_kwargs": {"enable_thinking": True}}),
        ("effort/gpt-oss", None, {"reasoning_effort": "low"}),
        ("effort/gpt-oss", "medium", {"reasoning_effort": "medium"}),
    ],
)
async def test_the_provider_receives_the_thinking_it_understands(
    router: Router, model: str, requested: str | None, sent: dict
) -> None:
    extra = {} if requested is None else {"reasoning_effort": requested}

    await router.acompletion(model=model, messages=[{"role": "user", "content": "hi"}], **extra)

    body = _Provider.bodies[-1]
    assert {key: body[key] for key in sent} == sent
    assert ("reasoning_effort" in body) == ("reasoning_effort" in sent)
