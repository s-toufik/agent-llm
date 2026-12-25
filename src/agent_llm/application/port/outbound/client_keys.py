from enum import StrEnum
from typing import Protocol

from agent_llm.domain.model import Client


class KeyChange(StrEnum):
    KEPT = "kept"
    CREATED = "created"


class ClientKeys(Protocol):
    async def ensure(self, client: Client) -> KeyChange: ...
