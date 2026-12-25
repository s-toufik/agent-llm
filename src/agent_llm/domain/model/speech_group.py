from dataclasses import dataclass
from enum import StrEnum

from agent_llm.domain.exception.invalid_catalog import InvalidCatalog
from agent_llm.domain.model.model import Model


class SpeechMode(StrEnum):
    TRANSCRIPTION = "audio_transcription"
    SPEECH = "audio_speech"


@dataclass(frozen=True, slots=True)
class SpeechGroup:
    name: str
    mode: SpeechMode
    chain: tuple[Model, ...]

    def __post_init__(self) -> None:
        if not self.chain:
            raise InvalidCatalog(f"speech group {self.name} has no model")
