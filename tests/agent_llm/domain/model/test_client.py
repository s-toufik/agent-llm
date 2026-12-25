import pytest

from agent_llm.domain.exception import InvalidCatalog
from agent_llm.domain.model import Client


def test_a_client_never_shows_its_key() -> None:
    assert "sk-secret" not in repr(Client("agents", "sk-secret"))


@pytest.mark.parametrize(("alias", "key"), [("", "sk-a"), ("agents", " ")])
def test_a_client_needs_an_alias_and_a_key(alias: str, key: str) -> None:
    with pytest.raises(InvalidCatalog):
        Client(alias, key)
