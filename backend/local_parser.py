"""
Local command parser — no API key, no internet, instant responses.
Maps natural language to tool + args using regex pattern matching.
"""

import re
import os


def _clean(text: str) -> str:
    return re.sub(r'\s+', ' ', text.strip())


def _expand(path: str) -> str:
    path = path.strip().strip('"\'')
    aliases = {
        'desktop': os.path.expanduser('~/Desktop'),
        'documents': os.path.expanduser('~/Documents'),
        'downloads': os.path.expanduser('~/Downloads'),
        'pictures': os.path.expanduser('~/Pictures'),
        'music': os.path.expanduser('~/Music'),
        'videos': os.path.expanduser('~/Videos'),
    }
    if path.lower() in aliases:
        return aliases[path.lower()]
    return os.path.expanduser(path)


# ── BROWSER ───────────────────────────────────────────────────────────────────

def _browser(low: str, orig: str):
    # youtube play
    m = re.search(r'(?:play|watch)\s+(.+?)\s+(?:on\s+)?youtube', low)
    if m:
        q = m.group(1).strip()
        return {"tool": "browser_youtube_play", "args": {"query": q}, "message": f"Playing '{q}' on YouTube."}

    # open URL
    m = re.search(r'(?:open|go to|navigate to|visit|launch)\s+((?:https?://)?[\w\-]+\.[\w\.\-/\?=&#%]+)', low)
    if m:
        url = m.group(1)
        if not url.startswith('http'):
            url = 'https://' + url
        return {"tool": "browser_open_url", "args": {"url": url}, "message": f"Opening {url}."}

    # search
    m = re.search(r'(?:search|google|bing|look up|find online)\s+(?:for\s+)?(.+)', low)
    if m:
        q = m.group(1).rstrip('.')
        return {"tool": "browser_search", "args": {"query": q}, "message": f"Searching for '{q}'."}

    if re.search(r'new tab', low):
        return {"tool": "browser_new_tab", "args": {}, "message": "Opening new tab."}
    if re.search(r'close tab', low):
        return {"tool": "browser_close_tab", "args": {}, "message": "Closing tab."}
    if re.search(r'reload|refresh page|refresh tab', low):
        return {"tool": "browser_reload", "args": {}, "message": "Reloading page."}
    if re.search(r'go back|browser back', low):
        return {"tool": "browser_back", "args": {}, "message": "Going back."}
    if re.search(r'go forward|browser forward', low):
        return {"tool": "browser_forward", "args": {}, "message": "Going forward."}
    if re.search(r'new (?:browser )?window', low):
        return {"tool": "browser_new_window", "args": {}, "message": "Opening new window."}

    m = re.search(r'find (?:on page\s+)?["\']?(.+?)["\']?\s*on (?:this )?page', low)
    if m:
        return {"tool": "browser_find_on_page", "args": {"text": m.group(1)}, "message": f"Finding '{m.group(1)}' on page."}


# ── NOTES ─────────────────────────────────────────────────────────────────────

def _notes(low: str, orig: str):
    # create note
    m = re.search(r'create\s+(?:a\s+)?note\s+(?:called|named|titled?|with title)?\s*["\']?(.+?)["\']?(?:\s+with\s+content\s+(.+))?$', low)
    if m:
        title   = m.group(1).strip()
        content = (m.group(2) or '').strip()
        return {"tool": "notes_create_note", "args": {"title": title, "content": content}, "message": f"Created note '{title}'."}

    # list notes
    if re.search(r'(?:list|show|get)\s+(?:all\s+)?(?:my\s+)?notes', low):
        return {"tool": "notes_list_notes", "args": {}, "message": "Listing notes."}

    # read / open note
    m = re.search(r'(?:read|open|show|get)\s+(?:(?:my\s+)?note\s+(?:called|named)?\s*)["\']?(.+?)["\']?$', low)
    if m:
        return {"tool": "notes_read_note", "args": {"title": m.group(1).strip()}, "message": f"Reading note '{m.group(1).strip()}'."}

    # update note
    m = re.search(r'update\s+(?:(?:my\s+)?note\s+(?:called|named)?\s*)["\']?(.+?)["\']?\s+with\s+content\s+(.+)$', low)
    if m:
        title, content = m.group(1).strip(), m.group(2).strip()
        return {"tool": "notes_update_note", "args": {"title": title, "content": content}, "message": f"Updated note '{title}'."}

    # delete note
    m = re.search(r'delete\s+(?:(?:my\s+)?note\s+(?:called|named)?\s*)["\']?(.+?)["\']?$', low)
    if m and 'note' in low:
        return {"tool": "notes_delete_note", "args": {"title": m.group(1).strip()}, "message": f"Deleted note '{m.group(1).strip()}'."}

    # create notes folder
    m = re.search(r'create\s+(?:a\s+)?notes?\s+folder\s+(?:called|named)?\s*["\']?(.+?)["\']?$', low)
    if m:
        return {"tool": "notes_create_folder", "args": {"folder_name": m.group(1).strip()}, "message": f"Created notes folder '{m.group(1).strip()}'."}


# ── TASKS ─────────────────────────────────────────────────────────────────────

def _tasks(low: str, orig: str):
    # add task to list
    m = re.search(r'add\s+(?:a\s+)?(?:task|todo|reminder)\s+["\']?(.+?)["\']?\s+(?:to|in)\s+(?:the\s+)?["\']?(.+?)["\']?\s+list', low)
    if m:
        title, lst = m.group(1).strip(), m.group(2).strip()
        return {"tool": "tasks_add_task", "args": {"list_name": lst, "title": title}, "message": f"Added '{title}' to '{lst}'."}

    # remind me
    m = re.search(r'remind me (?:to\s+)?(.+?)(?:\s+at\s+(.+))?$', low)
    if m:
        title, due = m.group(1).strip(), (m.group(2) or '').strip()
        return {"tool": "tasks_add_task", "args": {"list_name": "Reminders", "title": title, "due_date": due}, "message": f"Reminder set: '{title}'."}

    # list tasks
    m = re.search(r'(?:show|list|get)\s+(?:my\s+)?(?:tasks?|todos?|reminders?)\s+(?:in|from)\s+(?:the\s+)?["\']?(.+?)["\']?\s+list', low)
    if m:
        return {"tool": "tasks_list_tasks", "args": {"list_name": m.group(1).strip()}, "message": f"Listing tasks in '{m.group(1).strip()}'."}

    if re.search(r'(?:show|list)\s+(?:all\s+)?(?:my\s+)?(?:tasks|todos|reminders)', low):
        return {"tool": "tasks_list_tasks", "args": {"list_name": "Tasks"}, "message": "Listing tasks."}

    # create list
    m = re.search(r'create\s+(?:a\s+)?(?:task\s+)?list\s+(?:called|named)?\s*["\']?(.+?)["\']?$', low)
    if m:
        return {"tool": "tasks_create_list", "args": {"name": m.group(1).strip()}, "message": f"Created list '{m.group(1).strip()}'."}

    # complete task
    m = re.search(r'(?:complete|done|finish|mark)\s+(?:task\s+)?["\']?(.+?)["\']?\s+(?:in|from)\s+["\']?(.+?)["\']?\s+list', low)
    if m:
        return {"tool": "tasks_complete_task", "args": {"list_name": m.group(2).strip(), "title": m.group(1).strip()}, "message": f"Marked '{m.group(1).strip()}' as done."}


# ── MAIL ──────────────────────────────────────────────────────────────────────

def _mail(low: str, orig: str):
    m = re.search(r'send\s+(?:an?\s+)?(?:email|mail)\s+to\s+([\w.\-+]+@[\w.\-]+)', low)
    if m:
        addr = m.group(1)
        subj_m = re.search(r'(?:with\s+subject|subject[:\s]+)\s*["\']?(.+?)["\']?(?:\s+(?:and\s+)?(?:body|content|message)|$)', low)
        body_m = re.search(r'(?:body|content|message)[:\s]+["\']?(.+)', low)
        subject = subj_m.group(1).strip() if subj_m else 'No subject'
        body    = body_m.group(1).strip() if body_m else ''
        return {"tool": "mail_send_email", "args": {"to_address": addr, "subject": subject, "content": body}, "message": f"Sending email to {addr}."}

    if re.search(r'(?:show|list|check)\s+(?:my\s+)?(?:emails?|inbox|mails?)', low):
        return {"tool": "mail_list_emails", "args": {}, "message": "Listing inbox emails."}


# ── FILE EXPLORER ─────────────────────────────────────────────────────────────

def _explorer(low: str, orig: str):
    # create folder
    m = re.search(r'create\s+(?:a\s+)?(?:new\s+)?folder\s+(?:called|named)?\s*["\']?(.+?)["\']?(?:\s+(?:on|in|at|inside)\s+(.+))?$', low)
    if m and 'note' not in low:
        name     = m.group(1).strip()
        location = (m.group(2) or 'Desktop').strip()
        base     = _expand(location)
        full     = os.path.join(base, name)
        return {"tool": "explorer_create_folder", "args": {"path": full}, "message": f"Created folder '{name}' in {location}."}

    # list folder
    m = re.search(r'(?:list|show)\s+(?:files?\s+in|contents?\s+of|folder)\s+["\']?(.+?)["\']?$', low)
    if m:
        return {"tool": "explorer_list_folder", "args": {"path": _expand(m.group(1).strip())}, "message": f"Listing contents of '{m.group(1).strip()}'."}

    # open file explorer / desktop / documents
    if re.search(r'open\s+(?:file\s+)?explorer', low):
        return {"tool": "explorer_open", "args": {"path": os.path.expanduser('~')}, "message": "Opening File Explorer."}
    if re.search(r'open\s+(?:the\s+)?desktop', low):
        return {"tool": "explorer_open", "args": {"path": os.path.expanduser('~/Desktop')}, "message": "Opening Desktop."}
    if re.search(r'open\s+(?:the\s+)?documents', low):
        return {"tool": "explorer_open", "args": {"path": os.path.expanduser('~/Documents')}, "message": "Opening Documents."}
    if re.search(r'open\s+(?:the\s+)?downloads', low):
        return {"tool": "explorer_open", "args": {"path": os.path.expanduser('~/Downloads')}, "message": "Opening Downloads."}

    # open a specific file (has extension)
    m = re.search(r'open\s+["\']?(.+\.\w{2,5})["\']?', low)
    if m:
        return {"tool": "explorer_open", "args": {"path": _expand(m.group(1).strip())}, "message": f"Opening '{m.group(1).strip()}'."}

    # reveal in explorer
    m = re.search(r'(?:reveal|locate|show in explorer)\s+["\']?(.+?)["\']?$', low)
    if m:
        return {"tool": "explorer_reveal", "args": {"path": _expand(m.group(1).strip())}, "message": f"Revealed '{m.group(1).strip()}' in Explorer."}

    # delete file/folder
    m = re.search(r'delete\s+(?:file\s+|folder\s+)?["\']?(.+?)["\']?$', low)
    if m and 'note' not in low and 'task' not in low and 'list' not in low and 'email' not in low:
        return {"tool": "explorer_delete", "args": {"path": _expand(m.group(1).strip())}, "message": f"Deleted '{m.group(1).strip()}'."}

    # move item
    m = re.search(r'move\s+["\']?(.+?)["\']?\s+to\s+["\']?(.+?)["\']?$', low)
    if m and 'note' not in low and 'email' not in low:
        return {"tool": "explorer_move_item", "args": {"source": _expand(m.group(1).strip()), "destination": _expand(m.group(2).strip())}, "message": f"Moved '{m.group(1).strip()}' to '{m.group(2).strip()}'."}

    # copy item
    m = re.search(r'copy\s+["\']?(.+?)["\']?\s+to\s+["\']?(.+?)["\']?$', low)
    if m:
        return {"tool": "explorer_copy_item", "args": {"source": _expand(m.group(1).strip()), "destination": _expand(m.group(2).strip())}, "message": f"Copied '{m.group(1).strip()}' to '{m.group(2).strip()}'."}


# ── MEDIA ─────────────────────────────────────────────────────────────────────

def _media(low: str, orig: str):
    if re.search(r'open spotify', low):
        return {"tool": "media_open_spotify", "args": {}, "message": "Opening Spotify."}
    if re.search(r'next (?:song|track)|skip (?:song|track|to next)', low):
        return {"tool": "media_next_track", "args": {}, "message": "Next track."}
    if re.search(r'previous (?:song|track)|go back (?:a )?(?:song|track)', low):
        return {"tool": "media_previous_track", "args": {}, "message": "Previous track."}
    if re.search(r'stop (?:music|playing|media|song)', low):
        return {"tool": "media_stop", "args": {}, "message": "Stopped."}
    if re.search(r'(?:play|resume)\s+(?:music|song|audio|media|spotify)', low):
        return {"tool": "media_play", "args": {}, "message": "Playing."}
    if re.search(r'pause\s+(?:music|song|audio|media|spotify)', low):
        return {"tool": "media_pause", "args": {}, "message": "Paused."}
    if re.search(r'volume up|turn (?:the )?(?:volume|sound) up|louder', low):
        return {"tool": "media_volume_up", "args": {}, "message": "Volume up."}
    if re.search(r'volume down|turn (?:the )?(?:volume|sound) down|quieter|softer', low):
        return {"tool": "media_volume_down", "args": {}, "message": "Volume down."}
    if re.search(r'\bmute\b|silence (?:audio|sound|music)', low):
        return {"tool": "media_mute", "args": {}, "message": "Muted."}

    m = re.search(r'play\s+(?:file\s+)?["\']?(.+\.\w{2,4})["\']?', low)
    if m:
        return {"tool": "media_open_file", "args": {"file_path": _expand(m.group(1))}, "message": f"Playing '{m.group(1)}'."}


# ── OFFICE ────────────────────────────────────────────────────────────────────

def _office(low: str, orig: str):
    # Word
    m = re.search(r'create\s+(?:a\s+)?(?:new\s+)?(?:word\s+)?document\s+(?:called|named)?\s*["\']?(.+?)["\']?$', low)
    if m:
        return {"tool": "word_create_document", "args": {"name": m.group(1).strip()}, "message": f"Created Word document '{m.group(1).strip()}'."}
    if re.search(r'create\s+(?:a\s+)?(?:new\s+)?word\s+document$', low):
        return {"tool": "word_create_document", "args": {}, "message": "Created new Word document."}

    # Excel
    m = re.search(r'create\s+(?:a\s+)?(?:new\s+)?(?:excel\s+)?(?:spreadsheet|workbook)\s+(?:called|named)?\s*["\']?(.+?)["\']?$', low)
    if m:
        return {"tool": "excel_create_workbook", "args": {"name": m.group(1).strip()}, "message": f"Created spreadsheet '{m.group(1).strip()}'."}
    if re.search(r'create\s+(?:a\s+)?(?:new\s+)?(?:excel\s+spreadsheet|excel\s+workbook)$', low):
        return {"tool": "excel_create_workbook", "args": {}, "message": "Created new Excel workbook."}

    # PowerPoint
    m = re.search(r'create\s+(?:a\s+)?(?:new\s+)?(?:powerpoint|ppt|presentation|slideshow)\s+(?:called|named)?\s*["\']?(.+?)["\']?$', low)
    if m:
        return {"tool": "powerpoint_create_presentation", "args": {"name": m.group(1).strip()}, "message": f"Created presentation '{m.group(1).strip()}'."}
    if re.search(r'create\s+(?:a\s+)?(?:new\s+)?(?:powerpoint|ppt|presentation|slideshow)$', low):
        return {"tool": "powerpoint_create_presentation", "args": {}, "message": "Created new presentation."}


# ── Main entry point ──────────────────────────────────────────────────────────

def parse_command(text: str) -> dict:
    text = _clean(text)
    low  = text.lower()

    result = (
        _browser(low, text) or
        _notes(low, text)   or
        _tasks(low, text)   or
        _mail(low, text)    or
        _explorer(low, text) or
        _media(low, text)   or
        _office(low, text)
    )

    if result:
        return result

    return {
        "tool": None,
        "args": {},
        "message": (
            f"I didn't understand: \"{text}\"\n\n"
            "Try commands like:\n"
            "  open youtube.com\n"
            "  search for Python tutorials\n"
            "  create a note called Shopping List with content Milk, Eggs\n"
            "  list all my notes\n"
            "  read my note called Shopping List\n"
            "  create folder Projects on Desktop\n"
            "  play music  /  next song  /  volume up\n"
            "  create a Word document called Report\n"
            "  add task Buy groceries to Shopping list\n"
            "  send email to x@example.com with subject Hello"
        )
    }
