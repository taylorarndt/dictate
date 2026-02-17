from collections.abc import Callable

from pynput import keyboard


class HotkeyListener:
    def __init__(self, combo: str, on_activate: Callable[[], None]) -> None:
        self._on_activate = on_activate
        # HotKey.parse handles strings like '<cmd>+<shift>+d'
        self._hotkey = keyboard.HotKey(
            keyboard.HotKey.parse(combo),
            self._on_activate,
        )
        self._listener: keyboard.Listener | None = None

    def _on_press(self, key: keyboard.Key | keyboard.KeyCode | None) -> None:
        if key is not None:
            self._hotkey.press(self._listener.canonical(key))  # type: ignore[union-attr]

    def _on_release(self, key: keyboard.Key | keyboard.KeyCode | None) -> None:
        if key is not None:
            self._hotkey.release(self._listener.canonical(key))  # type: ignore[union-attr]

    def run(self) -> None:
        """Start the hotkey listener. Blocks the calling thread."""
        with keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release,
        ) as listener:
            self._listener = listener
            listener.join()
