import os
from dataclasses import dataclass, field


MODEL_ALIASES: dict[str, str] = {
    "tiny.en": "mlx-community/whisper-tiny.en-mlx",
    "tiny": "mlx-community/whisper-tiny-mlx",
    "base.en": "mlx-community/whisper-base.en-mlx",
    "base": "mlx-community/whisper-base-mlx",
    "small.en": "mlx-community/whisper-small.en-mlx",
    "small": "mlx-community/whisper-small-mlx",
    "medium.en": "mlx-community/whisper-medium.en-mlx",
    "medium": "mlx-community/whisper-medium-mlx",
    "large-v3": "mlx-community/whisper-large-v3-mlx",
    "large-v3-turbo": "mlx-community/whisper-large-v3-turbo",
}

DEFAULT_HOTKEY = "<cmd>+<shift>+d"
_RAM_GB = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / (1024**3)
DEFAULT_MODEL = "medium.en" if _RAM_GB > 8 else "base.en"
DEFAULT_LANGUAGE = "en"
SAMPLE_RATE = 16000
CHANNELS = 1


@dataclass
class Config:
    hotkey: str = DEFAULT_HOTKEY
    model: str = DEFAULT_MODEL
    language: str = DEFAULT_LANGUAGE
    beep: bool = True
    preload: bool = True
    device: int | None = None

    @property
    def model_repo(self) -> str:
        return MODEL_ALIASES.get(self.model, self.model)
