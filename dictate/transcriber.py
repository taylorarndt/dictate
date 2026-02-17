import numpy as np
import mlx_whisper

from .config import Config, SAMPLE_RATE


class Transcriber:
    def __init__(self, config: Config) -> None:
        self._model_repo = config.model_repo
        self._language = config.language

    def preload(self) -> None:
        """Run a dummy transcription to download the model and warm the MLX compiler cache."""
        dummy = np.zeros(SAMPLE_RATE, dtype=np.float32)  # 1 second of silence
        mlx_whisper.transcribe(
            dummy,
            path_or_hf_repo=self._model_repo,
            language=self._language,
        )

    def transcribe(self, audio: np.ndarray) -> str:
        result = mlx_whisper.transcribe(
            audio,
            path_or_hf_repo=self._model_repo,
            language=self._language,
        )
        return result["text"].strip()
