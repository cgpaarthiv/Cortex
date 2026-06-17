"""
NOTES TOOLS (Windows)

File-based markdown notes stored in ~/Documents/Cortex-Notes/.
Each note is a .md file; folders map to subdirectories.
"""

import os
import shutil

NOTES_ROOT = os.path.expanduser("~/Documents/Cortex-Notes")


def _ensure_root():
    os.makedirs(NOTES_ROOT, exist_ok=True)


def _note_path(title: str, folder: str = "Notes") -> str:
    safe = title.replace("/", "-").replace("\\", "-")
    folder_path = os.path.join(NOTES_ROOT, folder)
    os.makedirs(folder_path, exist_ok=True)
    return os.path.join(folder_path, f"{safe}.md")


def create_note(title: str, content: str, folder: str = "Notes"):
    _ensure_root()
    path = _note_path(title, folder)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n{content}")


def list_notes(folder: str = "Notes") -> list:
    _ensure_root()
    folder_path = os.path.join(NOTES_ROOT, folder)
    if not os.path.isdir(folder_path):
        return []
    return [f[:-3] for f in os.listdir(folder_path) if f.endswith(".md")]


def read_note(title: str, folder: str = "Notes") -> str:
    path = _note_path(title, folder)
    if not os.path.exists(path):
        # search all folders
        for root, _, files in os.walk(NOTES_ROOT):
            for f in files:
                if f == f"{title}.md":
                    path = os.path.join(root, f)
                    break
    if not os.path.exists(path):
        raise FileNotFoundError(f"Note '{title}' not found")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def update_note(title: str, content: str, folder: str = "Notes"):
    path = _note_path(title, folder)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Note '{title}' not found")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n{content}")


def delete_note(title: str, folder: str = "Notes"):
    path = _note_path(title, folder)
    if os.path.exists(path):
        os.remove(path)
    else:
        raise FileNotFoundError(f"Note '{title}' not found")


def create_folder(folder_name: str):
    _ensure_root()
    os.makedirs(os.path.join(NOTES_ROOT, folder_name), exist_ok=True)


def move_note(title: str, target_folder: str, source_folder: str = "Notes"):
    src = _note_path(title, source_folder)
    if not os.path.exists(src):
        raise FileNotFoundError(f"Note '{title}' not found in '{source_folder}'")
    dst = _note_path(title, target_folder)
    shutil.move(src, dst)
