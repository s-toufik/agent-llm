from dataclasses import dataclass

from agent_llm.domain.exception.invalid_catalog import InvalidCatalog


@dataclass(frozen=True, slots=True)
class Client:
    alias: str
    key: str

    def __post_init__(self) -> None:
        if not self.alias.strip():
            raise InvalidCatalog("a client has no alias")
        if not self.key.strip():
            raise InvalidCatalog(f"client {self.alias} has no key")

    def __repr__(self) -> str:
        return f"Client(alias={self.alias!r})"
