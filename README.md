# Free Whisper

A lightweight voice-to-text overlay for Windows. Hold a hotkey, speak, and watch your words appear instantly — no hunting for input fields.

## How It Works

1. **Install dependencies:** `pip install -r requirements.txt`
2. **Configure:** Edit `config.py` if you want a different model or hotkey
3. **Run:** Double-click `launch.bat` (or `python main.py`)
4. **Use:** Hold `Ctrl + Space` to record, release to transcribe and paste

The transcribed text is automatically pasted wherever your cursor is focused.

## Features

- **Hold-to-record** — Simple push-to-talk workflow
- **Visual feedback** — Animated waveform while listening, spinner during transcription
- **Auto-paste** — Text appears in your active window automatically
- **Configurable** — Choose Whisper model size, language, compute device (CPU/CUDA), and more

## Configuration

Edit `config.py` to customize behavior:

| Setting | Default | Description |
|---------|---------|-------------|
| `HOTKEY` | `Ctrl + Space` | pynput-format hotkey |
| `WHISPER_MODEL` | `medium` | Model size: tiny, base, small, medium, large-v3 |
| `LANGUAGE` | `None` | `None` = auto-detect, or set e.g. `"en"` |
| `DEVICE` | `None` | `None` = default mic, or set device index |
| `COMPUTE_DEVICE` | `cuda` | `cpu` or `cuda` (GPU) |
| `COMPUTE_TYPE` | `float16` | Quantization: int8, float16, float32 |

## Requirements

- Python 3.8+
- A microphone
- For GPU acceleration: CUDA-enabled ctranslate2

## Keyboard Shortcut

The overlay appears at the bottom-center of your screen while recording/transcribing.