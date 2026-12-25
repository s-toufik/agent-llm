import pytest

from agent_llm.domain.exception import InvalidCatalog
from agent_llm.domain.model import Provider, TemplateSwitch


@pytest.mark.parametrize(
    ("name", "route", "timeout"),
    [("", "groq", 40), ("a/b", "groq", 40), ("groq", "", 40), ("groq", "groq", 0)],
)
def test_a_provider_is_one_word_with_a_route_and_a_timeout(name, route, timeout) -> None:
    with pytest.raises(InvalidCatalog):
        Provider(name, route, None, None, timeout, TemplateSwitch())
