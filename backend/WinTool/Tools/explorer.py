"""
EXPLORER TOOLS (Windows)

File system operations using os/shutil + File Explorer via subprocess.
Equivalent of macOS Finder tools.
"""

import os
import shutil
import subprocess


def _expand(path: str) -> str:
    # On Windows with OneDrive, the real Desktop may be under OneDrive\Desktop
    # Use the shell's known folder path so ~/Desktop always resolves correctly.
    if path.startswith("~/Desktop") or path.startswith("~\\Desktop"):
        try:
            import ctypes.wintypes
            buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
            ctypes.windll.shell32.SHGetFolderPathW(0, 0x0000, 0, 0, buf)  # CSIDL_DESKTOP
            desktop = buf.value
            return path.replace("~/Desktop", desktop).replace("~\\Desktop", desktop)
        except Exception:
            pass
    return os.path.expanduser(path.replace("~/", os.path.expanduser("~") + "/"))


def create_folder(path: str):
    path = _expand(path)
    os.makedirs(path, exist_ok=True)


def list_folder(path: str) -> list:
    path = _expand(path)
    if not os.path.isdir(path):
        raise NotADirectoryError(f"Not a directory: {path}")
    return os.listdir(path)


def open_path(path: str):
    path = _expand(path)
    os.startfile(path)


def reveal_path(path: str):
    path = _expand(path)
    if os.path.isfile(path):
        subprocess.Popen(f'explorer /select,"{path}"')
    else:
        subprocess.Popen(f'explorer "{path}"')


def move_item(source: str, destination: str):
    source = _expand(source)
    destination = _expand(destination)
    shutil.move(source, destination)


def copy_item(source: str, destination: str):
    source = _expand(source)
    destination = _expand(destination)
    if os.path.isdir(source):
        shutil.copytree(source, destination, dirs_exist_ok=True)
    else:
        shutil.copy2(source, destination)


def delete_item(path: str):
    path = _expand(path)
    if os.path.isdir(path):
        shutil.rmtree(path)
    elif os.path.exists(path):
        os.remove(path)
    else:
        raise FileNotFoundError(f"Path not found: {path}")
