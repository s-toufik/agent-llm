from agent_llm.application.use_case import NameAnsweringModel
from tests.support import GPT_OSS, LIGHTNING, catalog


def test_a_chat_route_is_named_as_the_catalog_names_it() -> None:
    name = NameAnsweringModel(catalog())

    assert name(LIGHTNING.route) == LIGHTNING.name
    assert name(GPT_OSS.route) == GPT_OSS.name


def test_a_route_outside_the_chat_models_has_no_name() -> None:
    assert NameAnsweringModel(catalog())("groq/whisper-large-v3-turbo") is None
