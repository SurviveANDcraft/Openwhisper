import math
import numpy as np
import sounddevice as sd


class AudioRecorder:
    def __init__(self, sample_rate=16000, channels=1, device=None):
        self._sr = sample_rate
        self._ch = channels
        self._device = device
        self._chunks = []
        self._stream = None
        self._level = 0.0

    def _callback(self, indata, frames, time, status):
        chunk = indata[:, 0].copy()
        self._chunks.append(chunk)
        rms = float(np.sqrt(np.mean(chunk ** 2)))
        # Apply perceptual gain: boost quiet signals, keep loud ones capped.
        # log1p curve maps near-silence → visible movement, loud → 1.0
        self._level = min(1.0, math.log1p(rms * 80) / math.log1p(80))

    def start_recording(self):
        self._chunks = []
        self._level = 0.0
        self._stream = sd.InputStream(
            samplerate=self._sr,
            channels=self._ch,
            device=self._device,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()

    def stop_recording(self) -> np.ndarray:
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None
        if not self._chunks:
            return np.zeros(0, dtype="float32")
        return np.concatenate(self._chunks)

    def get_current_level(self) -> float:
        return self._level
