import sys
import time
import pyperclip
import pyautogui


def paste_text(text: str):
    pyperclip.copy(text)
    time.sleep(0.15)
    if sys.platform == "darwin":
        pyautogui.hotkey("command", "v")
    else:
        pyautogui.hotkey("ctrl", "v")
