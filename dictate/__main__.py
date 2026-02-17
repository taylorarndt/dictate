import argparse
import sys

import sounddevice as sd

from .config import Config, MODEL_ALIASES, REFINER_MODEL_ALIASES


def parse_args() -> Config:
    parser = argparse.ArgumentParser(
        prog="dictate",
        description="Terminal dictation tool using MLX Whisper. "
        "Press the hotkey to start recording, press again to transcribe and paste.",
    )
    parser.add_argument(
        "--hotkey",
        default=Config.hotkey,
        help="Global hotkey combo (default: %(default)s)",
    )
    parser.add_argument(
        "--model",
        default=Config.model,
        help="Whisper model name or HF repo (default: %(default)s). "
        f"Aliases: {', '.join(MODEL_ALIASES)}",
    )
    parser.add_argument(
        "--language",
        default=Config.language,
        help="Language code for transcription (default: %(default)s)",
    )
    parser.add_argument(
        "--no-beep",
        action="store_true",
        help="Disable audio feedback beeps",
    )
    parser.add_argument(
        "--no-preload",
        action="store_true",
        help="Skip model preloading at startup",
    )
    parser.add_argument(
        "--list-devices",
        action="store_true",
        help="List audio input devices and exit",
    )
    parser.add_argument(
        "--device",
        type=int,
        default=None,
        help="Audio input device index (see --list-devices)",
    )
    parser.add_argument(
        "--no-refine",
        action="store_true",
        help="Disable AI text refinement (output raw transcription)",
    )
    parser.add_argument(
        "--refiner-model",
        default=Config.refiner_model,
        help="Refiner LLM model name or HF repo (default: %(default)s). "
        f"Aliases: {', '.join(REFINER_MODEL_ALIASES)}",
    )

    args = parser.parse_args()

    if args.list_devices:
        print(sd.query_devices())
        sys.exit(0)

    return Config(
        hotkey=args.hotkey,
        model=args.model,
        language=args.language,
        beep=not args.no_beep,
        preload=not args.no_preload,
        device=args.device,
        refine=not args.no_refine,
        refiner_model=args.refiner_model,
    )


def main() -> None:
    config = parse_args()

    from .app import App

    app = App(config)
    app.run()


if __name__ == "__main__":
    main()
