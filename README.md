# 🎙️ Dictate

Voice-to-text for your Mac — completely on your device, no cloud, no subscriptions, no data leaving your machine.

## Why This Exists

I wanted to dictate into my terminal. That's it. Press a hotkey, talk, press it again, and have clean text appear wherever my cursor is.

Tools like Wispr Flow exist — and they're great — but they send your voice to the cloud, charge a subscription, and you're trusting someone else with everything you say. I didn't want that. I wanted something that runs entirely on my Mac, uses the same AI models the big tools use, and costs nothing.

So I built Dictate — a terminal-native dictation tool powered by [MLX Whisper](https://github.com/ml-explore/mlx-examples/tree/main/whisper) and a local LLM refiner. It runs on Apple Silicon, stays on your device, and it's free forever.

## What It Does

- **Press a hotkey, talk, press it again** — your speech gets transcribed and pasted wherever your cursor is
- **AI-powered cleanup** — a local LLM removes filler words, fixes grammar, adds punctuation, and handles self-corrections automatically
- **Context-aware formatting** — Dictate detects what app you're in and adjusts its output. Dictating an email? It formats like an email. In a code editor? It preserves technical terms. Chatting in Slack? It keeps things casual.
- **100% on-device** — nothing leaves your Mac. No cloud APIs, no accounts, no internet required after the first model download
- **Runs in the background** — install it as a system service and forget about it. It's always ready when you need it

## How It Works

Under the hood, Dictate uses two models — both optimized for Apple Silicon via the [MLX](https://github.com/ml-explore/mlx) framework:

1. **MLX Whisper** transcribes your voice to raw text
2. **A small local LLM** (Qwen 2.5 1.5B, ~1GB) cleans up that text — strips out the "ums" and "uhs," adds proper punctuation, fixes grammar, and formats it based on what app you're in

The whole pipeline runs locally. On an M-series Mac, you'll get your refined text back in a couple seconds.

## Requirements

- **macOS** on Apple Silicon (M1/M2/M3/M4)
- **Python 3.10+**
- **ffmpeg** — `brew install ffmpeg`

## Installation

```bash
# Clone the repo
git clone https://github.com/tayarndt/dictate.git
cd dictate

# Install
pip install -e .
```

The first time you run Dictate, it'll download the Whisper model and the refiner model from Hugging Face. After that, everything is cached locally.

## Usage

### Quick Start

```bash
dictate
```

That's it. Press **Cmd+Shift+D** to start recording, talk, press **Cmd+Shift+D** again to stop. Your refined text gets pasted wherever your cursor is.

### Run as a Background Service

If you want Dictate running all the time — ready whenever you press the hotkey:

```bash
./service.sh install    # Install and start the background service
./service.sh status     # Check if it's running
./service.sh log        # Watch the live log
./service.sh restart    # Restart after making changes
./service.sh uninstall  # Remove the background service
```

### Options

```bash
dictate --no-refine              # Skip AI cleanup — just raw transcription
dictate --refiner-model qwen-3b  # Use a bigger refiner model (better quality, more RAM)
dictate --model small.en         # Use a smaller/faster Whisper model
dictate --hotkey '<cmd>+<shift>+r'  # Change the hotkey
dictate --no-beep                # Turn off the start/stop sounds
dictate --list-devices           # See available microphones
dictate --device 2               # Pick a specific microphone
```

### Refiner Models

The refiner defaults to `qwen-1.5b` — small, fast, and works great on machines with 8GB of RAM. If you've got more headroom, you can step up:

| Alias | Model | RAM | Best For |
|-------|-------|-----|----------|
| `qwen-0.5b` | Qwen 2.5 0.5B | ~0.5GB | Ultra-light systems |
| `qwen-1.5b` | Qwen 2.5 1.5B | ~1GB | Most users (default) |
| `qwen-3b` | Qwen 2.5 3B | ~2GB | Better quality if you have the RAM |
| `qwen-7b` | Qwen 2.5 7B | ~4GB | Best quality — needs 16GB+ total |

### Whisper Models

Dictate auto-selects a Whisper model based on your RAM — `medium.en` if you've got more than 8GB, `base.en` otherwise. You can override this:

| Model | Speed | Quality |
|-------|-------|---------|
| `tiny.en` | Fastest | Good enough for clear speech |
| `base.en` | Fast | Solid for most use cases |
| `small.en` | Moderate | Noticeably better accuracy |
| `medium.en` | Slower | Great accuracy (default on 16GB+) |
| `large-v3-turbo` | Slowest | Best accuracy available |

### Context-Aware Formatting

Dictate automatically detects what app you're dictating into and adjusts how it cleans up your text:

- **Code editors** (VS Code, Cursor, Xcode, Zed) — preserves technical terms, camelCase, and developer jargon
- **Email** (Mail, Outlook) — professional formatting with proper paragraph breaks
- **Chat** (Slack, Discord, Messages) — keeps it casual and concise
- **AI tools** (ChatGPT, Claude in a browser) — formats as clear prompts
- **Terminals** — preserves command-like phrasing and technical terms
- **Everything else** — clean, general-purpose formatting

### Permissions

macOS will ask you for two permissions the first time:

1. **Microphone** — so Dictate can hear you (System Settings -> Privacy & Security -> Microphone)
2. **Accessibility** — so Dictate can paste text into your apps (System Settings -> Privacy & Security -> Accessibility)

## Privacy

Dictate doesn't phone home. It doesn't collect telemetry. It doesn't send your voice anywhere. Every bit of processing — speech recognition, AI cleanup, all of it — happens on your Mac. The models are downloaded once from Hugging Face and cached locally. After that, you could run Dictate on an airplane.

## License

MIT — do whatever you want with it.

## Contributing

This is open source because I think everyone should have access to good voice dictation without paying a subscription or giving up their privacy. If you want to help make it better — PRs are welcome.
