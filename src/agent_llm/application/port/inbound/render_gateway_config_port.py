from pathlib import Path
from typing import Protocol


class RenderGatewayConfigPort(Protocol):
    def __call__(self) -> Path: ...
