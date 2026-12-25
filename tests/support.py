from agent_llm.domain.model import (
    Catalog,
    Model,
    Provider,
    ReasoningEffort,
    RoutingPolicy,
    SpeechGroup,
    SpeechMode,
    TemplateSwitch,
    ThinkingLevel,
)

NVIDIA = Provider("nvidia", "nvidia_nim", "NVIDIA_API_KEY", None, 40, TemplateSwitch())
GROQ = Provider("groq", "groq", "GROQ_API_KEY", None, 40, ReasoningEffort())
LOCAL = Provider("local", "openai", None, "os.environ/LOCAL_LLM_URL", 110, TemplateSwitch())

LIGHTNING = Model(NVIDIA, "nvidia/nemotron-3.5-lightning-30b-a3b", NVIDIA.thinking)
GPT_OSS = Model(GROQ, "openai/gpt-oss-20b", ReasoningEffort(ThinkingLevel.LOW))
QWEN = Model(GROQ, "qwen/qwen3.8-27b", GROQ.thinking)
SMALL = Model(LOCAL, "qwen3.5-0.8b", LOCAL.thinking)
WHISPER = SpeechGroup(
    "whisper", SpeechMode.TRANSCRIPTION, (Model(GROQ, "whisper-large-v3-turbo", GROQ.thinking),)
)


def catalog(**changes: object) -> Catalog:
    fields: dict[str, object] = {
        "models": (LIGHTNING, GPT_OSS, QWEN, SMALL),
        "fallbacks": (LIGHTNING, SMALL),
        "speech": (WHISPER,),
        "routing": RoutingPolicy(60, 1),
    }
    fields.update(changes)
    return Catalog(**fields)
