import pytest

from agent_llm.domain.exception import InvalidCatalog
from agent_llm.domain.model import ReasoningEffort, RequestShape, TemplateSwitch, ThinkingLevel


@pytest.mark.parametrize(
    ("level", "enabled"),
    [(ThinkingLevel.NONE, False), (ThinkingLevel.LOW, True), (ThinkingLevel.HIGH, True)],
)
def test_a_template_switch_turns_thinking_on_for_any_level(level, enabled) -> None:
    assert TemplateSwitch().shape(level) == RequestShape(None, {"enable_thinking": enabled})


@pytest.mark.parametrize(
    ("when_off", "level", "effort"),
    [
        (ThinkingLevel.NONE, ThinkingLevel.NONE, "none"),
        (ThinkingLevel.LOW, ThinkingLevel.NONE, "low"),
        (ThinkingLevel.LOW, ThinkingLevel.MEDIUM, "medium"),
        (ThinkingLevel.NONE, ThinkingLevel.HIGH, "high"),
    ],
)
def test_a_reasoning_effort_passes_the_level_and_its_own_off(when_off, level, effort) -> None:
    assert ReasoningEffort(when_off).shape(level) == RequestShape(effort)


def test_thinking_off_cant_be_the_highest_level() -> None:
    with pytest.raises(InvalidCatalog):
        ReasoningEffort(ThinkingLevel.HIGH)
