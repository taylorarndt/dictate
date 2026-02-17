import os
from dataclasses import dataclass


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
DEFAULT_REFINER_MODEL = "qwen-1.5b"
SAMPLE_RATE = 16000
CHANNELS = 1

REFINER_MODEL_ALIASES: dict[str, str] = {
    "qwen-0.5b": "mlx-community/Qwen2.5-0.5B-Instruct-4bit",
    "qwen-1.5b": "mlx-community/Qwen2.5-1.5B-Instruct-4bit",
    "qwen-3b": "mlx-community/Qwen2.5-3B-Instruct-4bit",
    "qwen-7b": "mlx-community/Qwen2.5-7B-Instruct-4bit",
}


@dataclass
class Config:
    hotkey: str = DEFAULT_HOTKEY
    model: str = DEFAULT_MODEL
    language: str = DEFAULT_LANGUAGE
    beep: bool = True
    preload: bool = True
    device: int | None = None
    refine: bool = True
    refiner_model: str = DEFAULT_REFINER_MODEL

    @property
    def model_repo(self) -> str:
        return MODEL_ALIASES.get(self.model, self.model)

    @property
    def refiner_model_repo(self) -> str:
        return REFINER_MODEL_ALIASES.get(self.refiner_model, self.refiner_model)
