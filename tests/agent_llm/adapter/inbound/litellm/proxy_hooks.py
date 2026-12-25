from agent_llm.adapter.inbound.litellm import AnsweredByHook
from agent_llm.application.use_case import NameAnsweringModel
from tests.agent_llm.adapter.inbound.litellm.fake_provider import FAILING, SERVING, fallback_catalog

answered_by = AnsweredByHook(NameAnsweringModel(fallback_catalog(FAILING, SERVING)))
