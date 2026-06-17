"""
BROWSER TOOLS (Windows)

Controls the default browser using webbrowser module + pyautogui keyboard shortcuts.
Works with Chrome, Edge, Firefox, or any default browser.
"""

import webbrowser
import time
import subprocess
import urllib.parse

try:
    import pyautogui
    _HAS_PYAUTOGUI = True
except ImportError:
    _HAS_PYAUTOGUI = False


def _hotkey(*keys):
    if _HAS_PYAUTOGUI:
        pyautogui.hotkey(*keys)
        time.sleep(0.3)


def open_url(url: str):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    webbrowser.open(url)


def search_web(query: str):
    encoded = urllib.parse.quote_plus(query)
    webbrowser.open(f"https://www.google.com/search?q={encoded}")


def google_search(query: str):
    search_web(query)


def new_tab(url: str = ""):
    _hotkey("ctrl", "t")
    if url:
        time.sleep(0.5)
        open_url(url)


def reload():
    _hotkey("f5")


def go_back():
    _hotkey("alt", "left")


def go_forward():
    _hotkey("alt", "right")


def close_tab():
    _hotkey("ctrl", "w")


def new_window():
    _hotkey("ctrl", "n")


def find_on_page(text: str):
    _hotkey("ctrl", "f")
    if _HAS_PYAUTOGUI and text:
        time.sleep(0.3)
        pyautogui.typewrite(text, interval=0.05)


def youtube_play(query: str):
    encoded = urllib.parse.quote_plus(query)
    webbrowser.open(f"https://www.youtube.com/results?search_query={encoded}")
