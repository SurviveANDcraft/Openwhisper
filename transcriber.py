import os
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"

import numpy as np
from faster_whisper import WhisperModel


class Transcriber:
    def __init__(self, model_size="base", language=None, device="cpu", compute_type="int8"):
        print(f"[Whisper Overlay] Loading model '{model_size}'...")
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
        self._language = language
        print("[Whisper Overlay] Model ready.")

    def transcribe(self, audio: np.ndarray) -> str:
        segments, _ = self.model.transcribe(
            audio,
            beam_size=5,
            language=self._language,
            vad_filter=True,
        )
        return " ".join(s.text.strip() for s in segments)
