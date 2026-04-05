import threading
from pynput import keyboard


class HotkeyListener:
    """Listens for Ctrl+Alt+Space press/release globally."""

    def __init__(self, hotkey: str, on_press, on_release):
        # Parse keys from "<ctrl>+<alt>+<space>" format
        self._required = set()
        for part in hotkey.split("+"):
            part = part.strip().strip("<>")
            self._required.add(part.lower())
        self._on_press = on_press
        self._on_release = on_release
        self._held = set()
        self._active = False

    def _canonical(self, key):
        try:
            return key.char.lower() if key.char else None
        except AttributeError:
            name = key.name.lower() if hasattr(key, "name") else str(key).lower()
            # Normalize ctrl/alt/shift variants
            for alias in ("ctrl_l", "ctrl_r"):
                if name == alias:
                    return "ctrl"
            for alias in ("alt_l", "alt_r", "alt_gr"):
                if name == alias:
                    return "alt"
            for alias in ("shift_l", "shift_r"):
                if name == alias:
                    return "shift"
            return name

    def _on_key_press(self, key):
        name = self._canonical(key)
        if name in self._required:
            self._held.add(name)
            if self._held >= self._required and not self._active:
                self._active = True
                self._on_press()

    def _on_key_release(self, key):
        name = self._canonical(key)
        if name in self._required:
            if self._active:
                self._active = False
                self._on_release()
            self._held.discard(name)

    def start(self):
        listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release,
        )
        t = threading.Thread(target=listener.start, daemon=True)
        t.start()
        # Keep reference so it isn't GC'd
        self._listener = listener
