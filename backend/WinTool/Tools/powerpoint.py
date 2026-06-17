"""
POWERPOINT TOOLS (Windows)

Uses python-pptx for presentation operations.
Equivalent of macOS Keynote tools.
"""

import os

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    _HAS_PPTX = True
except ImportError:
    _HAS_PPTX = False

_ACTIVE_PATH = None


def _expand(path: str) -> str:
    return os.path.expanduser(path)


def create_presentation(theme: str = None, name: str = None) -> str:
    global _ACTIVE_PATH
    if not _HAS_PPTX:
        raise ImportError("python-pptx not installed. Run: pip install python-pptx")
    prs = Presentation()
    path = _expand(f"~/Documents/{name or 'New Presentation'}.pptx")
    prs.save(path)
    _ACTIVE_PATH = path
    os.startfile(path)
    return path


def open_presentation(path: str):
    global _ACTIVE_PATH
    path = _expand(path)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Presentation not found: {path}")
    _ACTIVE_PATH = path
    os.startfile(path)


def add_slide(title: str = "", content: str = "", path: str = None):
    global _ACTIVE_PATH
    if not _HAS_PPTX:
        raise ImportError("python-pptx not installed")
    target = _expand(path) if path else _ACTIVE_PATH
    if not target:
        raise RuntimeError("No active presentation. Call create_presentation first.")
    prs = Presentation(target)
    layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(layout)
    if title and slide.shapes.title:
        slide.shapes.title.text = title
    if content and len(slide.placeholders) > 1:
        slide.placeholders[1].text = content
    prs.save(target)
    _ACTIVE_PATH = target


def save_presentation(output_path: str = None):
    global _ACTIVE_PATH
    if not _ACTIVE_PATH:
        raise RuntimeError("No active presentation")
    if output_path:
        output_path = _expand(output_path)
        if not _HAS_PPTX:
            raise ImportError("python-pptx not installed")
        prs = Presentation(_ACTIVE_PATH)
        prs.save(output_path)
    return _ACTIVE_PATH


def close_presentation():
    global _ACTIVE_PATH
    _ACTIVE_PATH = None
    try:
        import win32com.client
        ppt = win32com.client.GetActiveObject("PowerPoint.Application")
        if ppt.Presentations.Count > 0:
            ppt.ActivePresentation.Close()
    except Exception:
        pass
