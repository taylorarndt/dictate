import enum
import shutil
import threading

from .config import Config
from .recorder import Recorder
from .transcriber import Transcriber
from .refiner import Refiner
from .context import detect_context
from .injector import inject
from .hotkey import HotkeyListener
from . import audio_feedback


class State(enum.Enum):
    IDLE = "idle"
    RECORDING = "recording"
    TRANSCRIBING = "transcribing"


class App:
    def __init__(self, config: Config) -> None:
        self._config = config
        self._state = State.IDLE
        self._lock = threading.Lock()
        self._recorder = Recorder(device=config.device)
        self._transcriber = Transcriber(config)
        self._refiner = Refiner(config) if config.refine else None
        self._app_context = None

    def _on_hotkey(self) -> None:
        with self._lock:
            if self._state == State.IDLE:
                self._state = State.RECORDING
                if self._refiner:
                    self._app_context = detect_context()
                if self._config.beep:
                    audio_feedback.beep_start()
                self._recorder.start()
                print("🎙️  Recording...")
            elif self._state == State.RECORDING:
                self._state = State.TRANSCRIBING
                audio = self._recorder.stop()
                if self._config.beep:
                    audio_feedback.beep_stop()
                print("⏳ Transcribing...")
                # Run transcription in a daemon thread to keep hotkey listener responsive
                thread = threading.Thread(
                    target=self._process, args=(audio,), daemon=True
                )
                thread.start()
            # Ignore hotkey during TRANSCRIBING

    def _process(self, audio) -> None:
        try:
            if audio.size == 0:
                print("⚠️  No audio recorded.")
                with self._lock:
                    self._state = State.IDLE
                return

            text = self._transcriber.transcribe(audio)

            if not text:
                print("⚠️  No speech detected.")
            else:
                if self._refiner:
                    ctx = self._app_context
                    print(f'📝 Raw: "{text}"')
                    print(f"✨ Refining ({ctx.category.value}: {ctx.app_name})..." if ctx else "✨ Refining...")
                    text = self._refiner.refine(text, context=ctx)
                print(f'✅ "{text}"')
                inject(text)
        except Exception as e:
            print(f"❌ Transcription error: {e}")
        finally:
            with self._lock:
                self._state = State.IDLE

    @staticmethod
    def _check_accessibility() -> bool:
        """Check Accessibility permission (no prompt). Returns True if granted."""
        try:
            from ApplicationServices import AXIsProcessTrusted
            return AXIsProcessTrusted()
        except Exception:
            return True

    def run(self) -> None:
        print(f"Dictate v0.1.0")
        print(f"  Model:   {self._config.model} ({self._config.model_repo})")
        print(f"  Refiner: {self._refiner.model_repo if self._refiner else 'off'}")
        print(f"  Hotkey:  {self._config.hotkey}")
        print()

        if not self._check_accessibility():
            print("⚠️  Accessibility permission not granted.")
            print("  Hotkey won't work until you add this app at:")
            print("  System Settings → Privacy & Security → Accessibility")
            print("  Then restart with: ./service.sh restart")
            print()

        if not shutil.which("ffmpeg"):
            print("❌ ffmpeg not found. Install it with: brew install ffmpeg")
            return

        if self._config.preload:
            print("Loading transcription model (first run downloads it)...")
            try:
                self._transcriber.preload()
            except Exception as e:
                print(f"❌ Failed to load transcription model: {e}")
                return
            print("Transcription model loaded.")

            if self._refiner:
                print("Loading refiner model (first run downloads it)...")
                try:
                    self._refiner.preload()
                except Exception as e:
                    print(f"❌ Failed to load refiner model: {e}")
                    return
                print("Refiner model loaded.")

        print(f"Listening for {self._config.hotkey} — press Ctrl+C to quit.")
        try:
            listener = HotkeyListener(self._config.hotkey, self._on_hotkey)
            listener.run()
        except ValueError as e:
            print(f"❌ Invalid hotkey format: {e}")
            print("  Example: --hotkey '<cmd>+<shift>+d'")
        except KeyboardInterrupt:
            print("\nBye!")
