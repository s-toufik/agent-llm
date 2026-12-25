from typing import Protocol


class NameAnsweringModelPort(Protocol):
    def __call__(self, route: str) -> str | None: ...
