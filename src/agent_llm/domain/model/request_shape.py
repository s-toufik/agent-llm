from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class RequestShape:
    reasoning_effort: str | None
    template_kwargs: Mapping[str, object] = field(default_factory=dict)
