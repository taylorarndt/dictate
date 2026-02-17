import subprocess
import time


def _get_clipboard() -> str:
    result = subprocess.run(["pbpaste"], capture_output=True, text=True)
    return result.stdout


def _set_clipboard(text: str) -> None:
    subprocess.run(["pbcopy"], input=text, text=True, check=True)


def _simulate_paste() -> None:
    result = subprocess.run(
        [
            "osascript",
            "-e",
            'tell application "System Events" to keystroke "v" using command down',
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        stderr = result.stderr.lower()
        if "not allowed assistive access" in stderr or "1002" in stderr:
            raise RuntimeError(
                "Accessibility access denied. Grant permission at:\n"
                "  System Settings → Privacy & Security → Accessibility\n"
                "  Enable access for your terminal app."
            )
        raise RuntimeError(f"osascript paste failed: {result.stderr.strip()}")


def inject(text: str) -> None:
    """Copy text to clipboard, simulate Cmd+V paste, then restore the original clipboard."""
    original = _get_clipboard()

    _set_clipboard(text)
    time.sleep(0.05)  # 50ms for clipboard to settle

    _simulate_paste()
    time.sleep(0.1)  # 100ms for paste to complete

    _set_clipboard(original)
