import pytest

from agent_llm.domain.exception import InvalidCatalog
from agent_llm.domain.model import RoutingPolicy


@pytest.mark.parametrize(("cooldown", "fails"), [(-1, 1), (60, -1)])
def test_routing_numbers_cant_be_negative(cooldown: int, fails: int) -> None:
    with pytest.raises(InvalidCatalog):
        RoutingPolicy(cooldown, fails)
