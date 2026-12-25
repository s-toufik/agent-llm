import json
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from agent_llm.domain.model import Catalog, Model, Provider, ReasoningEffort, RoutingPolicy

FAILING = "failing"
SERVING = "serving"
BASES: dict[str, str] = {}


class _Provider(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if f"/{FAILING}/" in self.path:
            self._send(500, "application/json", b'{"error": "down"}')
        elif body.get("stream"):
            self._send(200, "text/event-stream", _stream())
        else:
            self._send(200, "application/json", json.dumps(_answer()).encode())

    def _send(self, status: int, kind: str, payload: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args: object) -> None:
        return


def _answer() -> dict[str, object]:
    return {
        "id": "1",
        "object": "chat.completion",
        "created": 0,
        "model": "provider",
        "choices": [
            {"index": 0, "message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}
        ],
        "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
    }


def _stream() -> bytes:
    deltas = [({"role": "assistant", "content": "ok"}, None), ({}, "stop")]
    lines = [
        "data: "
        + json.dumps(
            {
                "id": "1",
                "object": "chat.completion.chunk",
                "created": 0,
                "model": "provider",
                "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
            }
        )
        for delta, finish in deltas
    ]
    return ("\n\n".join([*lines, "data: [DONE]"]) + "\n\n").encode()


@contextmanager
def running() -> Iterator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Provider)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    BASES[FAILING] = f"{base}/{FAILING}/v1"
    BASES[SERVING] = f"{base}/{SERVING}/v1"
    try:
        yield base
    finally:
        server.shutdown()


def fallback_catalog(first: str, fallback: str) -> Catalog:
    models = tuple(
        Model(
            Provider(
                name, "openai", None, f"os.environ/FAKE_{name.upper()}_URL", 5, ReasoningEffort()
            ),
            f"{name}-model",
            ReasoningEffort(),
        )
        for name in (first, fallback)
    )
    return Catalog(models=models, fallbacks=(models[1],), speech=(), routing=RoutingPolicy(0, 100))
