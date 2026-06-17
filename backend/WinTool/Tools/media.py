"""
MEDIA TOOLS (Windows)

Controls media playback using Windows virtual key codes (no dependencies needed).
Works with any media player (Spotify, Windows Media Player, etc.) that handles
system media keys.
"""

import ctypes
import os
import subprocess

_user32 = ctypes.windll.user32

VK_MEDIA_PLAY_PAUSE = 0xB3
VK_MEDIA_NEXT_TRACK = 0xB0
VK_MEDIA_PREV_TRACK = 0xB1
VK_MEDIA_STOP       = 0xB2
VK_VOLUME_UP        = 0xAF
VK_VOLUME_DOWN      = 0xAE
VK_VOLUME_MUTE      = 0xAD

KEYEVENTF_KEYUP = 0x0002


def _press(vk: int):
    _user32.keybd_event(vk, 0, 0, 0)
    _user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)


def play():
    _press(VK_MEDIA_PLAY_PAUSE)


def pause():
    _press(VK_MEDIA_PLAY_PAUSE)


def play_pause():
    _press(VK_MEDIA_PLAY_PAUSE)


def next_track():
    _press(VK_MEDIA_NEXT_TRACK)


def previous_track():
    _press(VK_MEDIA_PREV_TRACK)


def stop():
    _press(VK_MEDIA_STOP)


def volume_up():
    _press(VK_VOLUME_UP)


def volume_down():
    _press(VK_VOLUME_DOWN)


def mute():
    _press(VK_VOLUME_MUTE)


def open_file(file_path: str):
    path = os.path.expanduser(file_path)
    os.startfile(path)


def open_spotify():
    appdata = os.environ.get("APPDATA", "")
    spotify = os.path.join(appdata, "Spotify", "Spotify.exe")
    if os.path.exists(spotify):
        subprocess.Popen([spotify])
    else:
        subprocess.Popen(["start", "spotify:"], shell=True)
