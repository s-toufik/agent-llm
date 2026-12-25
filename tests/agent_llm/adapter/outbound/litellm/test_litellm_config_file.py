from pathlib import Path

import yaml

from agent_llm.adapter.outbound.litellm import LiteLlmConfigFile, LiteLlmSettings
from tests.support import catalog

SETTINGS = LiteLlmSettings("LITELLM_MASTER_KEY", ("prometheus", "hooks.thinking"), "30d")


def _document() -> dict:
    return LiteLlmConfigFile(Path("unused"), SETTINGS).document(catalog())


def test_each_chat_model_is_a_group_of_its_chain_in_order() -> None:
    groups = [
        (entry["model_name"], entry["litellm_params"]["model"], entry["litellm_params"]["order"])
        for entry in _document()["model_list"]
        if entry["model_name"] == "groq/gpt-oss-20b"
    ]

    assert groups == [
        ("groq/gpt-oss-20b", "groq/openai/gpt-oss-20b", 1),
        ("groq/gpt-oss-20b", "nvidia_nim/nvidia/nemotron-3.5-lightning-30b-a3b", 2),
        ("groq/gpt-oss-20b", "openai/qwen3.5-0.8b", 3),
    ]


def test_a_deployment_carries_its_providers_key_base_and_mode() -> None:
    entries = {
        (entry["model_name"], entry["litellm_params"]["order"]): entry
        for entry in _document()["model_list"]
    }

    assert entries[("local/qwen3.5-0.8b", 1)] == {
        "model_name": "local/qwen3.5-0.8b",
        "litellm_params": {
            "model": "openai/qwen3.5-0.8b",
            "api_base": "os.environ/LOCAL_LLM_URL",
            "api_key": "none",
            "timeout": 110,
            "order": 1,
        },
        "model_info": {"mode": "chat"},
    }
    assert entries[("whisper", 1)]["litellm_params"]["api_key"] == "os.environ/GROQ_API_KEY"
    assert entries[("whisper", 1)]["model_info"] == {"mode": "audio_transcription"}


def test_the_default_alias_points_at_the_first_model_and_stays_hidden() -> None:
    router = _document()["router_settings"]

    assert router["model_group_alias"] == {
        "default": {"model": "nvidia/nemotron-3.5-lightning-30b-a3b", "hidden": True}
    }
    assert (router["num_retries"], router["allowed_fails"], router["cooldown_time"]) == (0, 1, 60)


def test_the_gateway_loads_the_hooks_and_keeps_no_prompt() -> None:
    document = _document()

    assert document["litellm_settings"]["callbacks"] == ["prometheus", "hooks.thinking"]
    assert document["general_settings"] == {
        "master_key": "os.environ/LITELLM_MASTER_KEY",
        "store_prompts_in_spend_logs": False,
        "maximum_spend_logs_retention_period": "30d",
    }


def test_the_file_is_written_and_read_back(tmp_path: Path) -> None:
    path = LiteLlmConfigFile(tmp_path / "out" / "litellm.yaml", SETTINGS).write(catalog())

    assert yaml.safe_load(path.read_text()) == _document()
