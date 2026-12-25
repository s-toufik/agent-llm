from enum import StrEnum


class ThinkingLevel(StrEnum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def wanted(self) -> bool:
        return self is not ThinkingLevel.NONE
