import queue

import numpy as np
import sounddevice as sd

from .config import SAMPLE_RATE, CHANNELS


class Recorder:
    def __init__(self, device: int | None = None) -> None:
        self._device = device
        self._queue: queue.Queue[np.ndarray] = queue.Queue()
        self._stream: sd.InputStream | None = None

    def _callback(
        self, indata: np.ndarray, frames: int, time_info: object, status: sd.CallbackFlags
    ) -> None:
        if status:
            print(f"[recorder] {status}")
        self._queue.put(indata.copy())

    def start(self) -> None:
        self._queue = queue.Queue()
        try:
            self._stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype="float32",
                device=self._device,
                callback=self._callback,
            )
            self._stream.start()
        except sd.PortAudioError as e:
            if "Input/output error" in str(e) or "permission" in str(e).lower():
                raise RuntimeError(
                    "Microphone access denied. Grant permission at:\n"
                    "  System Settings → Privacy & Security → Microphone\n"
                    "  Enable access for your terminal app."
                ) from e
            raise

    def stop(self) -> np.ndarray:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        chunks: list[np.ndarray] = []
        while not self._queue.empty():
            chunks.append(self._queue.get())

        if not chunks:
            return np.array([], dtype=np.float32)

        audio = np.concatenate(chunks, axis=0)
        # Flatten to 1D (mono)
        if audio.ndim > 1:
            audio = audio[:, 0]
        return audio
