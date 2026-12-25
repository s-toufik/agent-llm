import os
from dataclasses import dataclass
from pathlib import Path
from typing import Self

import dotenv


@dataclass(frozen=True, slots=True)
class ProcessSettings:
    environment: str
    configuration_directory: Path

    @classmethod
    def from_environment(cls) -> Self:
        dotenv.load_dotenv()
        return cls(
            environment=os.getenv("APP_ENV", "debug"),
            configuration_directory=Path(os.getenv("CONFIGURATION_DIR", "./config")),
        )

    @property
    def configuration_file(self) -> Path:
        return self.configuration_directory / f"{self.environment}.yml"
