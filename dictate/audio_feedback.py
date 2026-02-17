import numpy as np
import sounddevice as sd

_DURATION = 0.1  # seconds
_OUTPUT_SAMPLE_RATE = 44100
_START_FREQ = 880  # Hz
_STOP_FREQ = 440  # Hz


def _make_tone(freq: float) -> np.ndarray:
    t = np.linspace(0, _DURATION, int(_OUTPUT_SAMPLE_RATE * _DURATION), endpoint=False, dtype=np.float32)
    tone = 0.3 * np.sin(2 * np.pi * freq * t)
    # Fade envelope to prevent clicks
    fade_len = int(_OUTPUT_SAMPLE_RATE * 0.01)  # 10ms fade
    fade_in = np.linspace(0, 1, fade_len, dtype=np.float32)
    fade_out = np.linspace(1, 0, fade_len, dtype=np.float32)
    tone[:fade_len] *= fade_in
    tone[-fade_len:] *= fade_out
    return tone


def beep_start() -> None:
    """Play a short high-pitched beep to indicate recording started. Blocks until complete."""
    try:
        tone = _make_tone(_START_FREQ)
        sd.play(tone, samplerate=_OUTPUT_SAMPLE_RATE)
        sd.wait()
    except Exception:
        pass  # Never let a beep failure crash the app


def beep_stop() -> None:
    """Play a short low-pitched beep to indicate recording stopped. Blocks until complete."""
    try:
        tone = _make_tone(_STOP_FREQ)
        sd.play(tone, samplerate=_OUTPUT_SAMPLE_RATE)
        sd.wait()
    except Exception:
        pass  # Never let a beep failure crash the app
