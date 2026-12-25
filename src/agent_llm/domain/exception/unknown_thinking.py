from collections.abc import Iterable


class UnknownThinking(ValueError):
    def __init__(self, value: object, levels: Iterable[str]) -> None:
        super().__init__(f"reasoning_effort {value!r} is not one of {', '.join(levels)}")
