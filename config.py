# ── Hotkey ────────────────────────────────────────────────────────────────────
HOTKEY = "<ctrl>+<space>"   # pynput format

# ── Whisper model ──────────────────────────────────────────────────────────────
# Available models (larger = slower but more accurate):
#   "tiny"    ~39M params  ~1GB VRAM  fastest
#   "base"    ~74M params  ~1GB VRAM  good balance  ← default
#   "small"   ~244M params ~2GB VRAM
#   "medium"  ~769M params ~5GB VRAM
#   "large-v1"
#   "large-v2"
#   "large-v3"            most accurate, slowest
WHISPER_MODEL = "medium"

# ── Language ───────────────────────────────────────────────────────────────────
# None = auto-detect; set to a language code to force, e.g. "en", "ro", "de"
LANGUAGE = None

# ── Audio ──────────────────────────────────────────────────────────────────────
SAMPLE_RATE = 16000   # Required by Whisper — do not change
CHANNELS = 1          # Mono
DEVICE = None         # None = system default mic; set to int index to pick a specific device

# ── Inference ──────────────────────────────────────────────────────────────────
# Device for faster-whisper: "cpu" or "cuda" (requires CUDA-enabled ctranslate2)
COMPUTE_DEVICE = "cuda"   # "cpu" or "cuda" — cuda requires CUDA-enabled ctranslate2
# Quantization: "int8" (fast/small on CPU), "float16" (best for GPU), "float32" (accurate/slow)
COMPUTE_TYPE = "float16"
