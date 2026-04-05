import threading
import config
from hotkey_listener import HotkeyListener
from recorder import AudioRecorder
from transcriber import Transcriber
from overlay import OverlayWindow
from paster import paste_text

MIN_DURATION_SEC = 0.3  # ignore recordings shorter than this


def main():
    transcriber = Transcriber(
        config.WHISPER_MODEL, config.LANGUAGE,
        config.COMPUTE_DEVICE, config.COMPUTE_TYPE,
    )
    recorder = AudioRecorder(config.SAMPLE_RATE, config.CHANNELS, config.DEVICE)
    overlay = OverlayWindow(recorder)
    _busy = threading.Event()  # prevent overlapping sessions

    def on_hotkey_press():
        if _busy.is_set():
            return
        recorder.start_recording()
        overlay.command_queue.put("show_listening")

    def on_hotkey_release():
        if _busy.is_set():
            return
        audio = recorder.stop_recording()
        overlay.command_queue.put("show_processing")
        _busy.set()

        def work():
            try:
                duration = len(audio) / config.SAMPLE_RATE
                if duration >= MIN_DURATION_SEC:
                    text = transcriber.transcribe(audio)
                else:
                    text = ""
            finally:
                overlay.command_queue.put("hide")
                _busy.clear()
            if text.strip():
                paste_text(text)

        threading.Thread(target=work, daemon=True).start()

    listener = HotkeyListener(config.HOTKEY, on_hotkey_press, on_hotkey_release)
    listener.start()
    print(f"[Whisper Overlay] Running. Hold {config.HOTKEY} to record.")
    overlay.run()


if __name__ == "__main__":
    main()
