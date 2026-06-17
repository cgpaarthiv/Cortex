"""
TASKS TOOLS (Windows)

JSON-based task manager stored in ~/Documents/Cortex-Tasks/tasks.json.
Equivalent of macOS Reminders.
"""

import os
import json
from datetime import datetime

TASKS_FILE = os.path.expanduser("~/Documents/Cortex-Tasks/tasks.json")


def _ensure():
    os.makedirs(os.path.dirname(TASKS_FILE), exist_ok=True)
    if not os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, "w") as f:
            json.dump({}, f)


def _load() -> dict:
    _ensure()
    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(data: dict):
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def create_list(name: str):
    data = _load()
    if name not in data:
        data[name] = []
    _save(data)


def delete_list(name: str):
    data = _load()
    data.pop(name, None)
    _save(data)


def add_task(list_name: str, title: str, notes: str = "", due_date: str = ""):
    data = _load()
    if list_name not in data:
        data[list_name] = []
    data[list_name].append({
        "title": title,
        "notes": notes,
        "due_date": due_date,
        "completed": False,
        "created": datetime.now().isoformat(),
    })
    _save(data)


def complete_task(list_name: str, title: str):
    data = _load()
    for task in data.get(list_name, []):
        if task["title"] == title:
            task["completed"] = True
            task["completed_at"] = datetime.now().isoformat()
    _save(data)


def list_tasks(list_name: str) -> list:
    data = _load()
    return data.get(list_name, [])


def delete_task(list_name: str, title: str):
    data = _load()
    if list_name in data:
        data[list_name] = [t for t in data[list_name] if t["title"] != title]
    _save(data)
