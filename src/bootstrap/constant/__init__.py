from typing import Final

PROMETHEUS: Final[str] = "prometheus"
THINKING_HOOK: Final[str] = "bootstrap.application.litellm_hooks.thinking"
ANSWERED_BY_HOOK: Final[str] = "bootstrap.application.litellm_hooks.answered_by"
HTTP_TIMEOUT_SECONDS: Final[float] = 30.0

__all__ = ["ANSWERED_BY_HOOK", "HTTP_TIMEOUT_SECONDS", "PROMETHEUS", "THINKING_HOOK"]
