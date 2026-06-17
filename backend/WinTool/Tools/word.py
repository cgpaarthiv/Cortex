"""
WORD TOOLS (Windows)

Uses python-docx for creating/editing Word documents.
Falls back to COM automation if Microsoft Word is installed.
"""

import os

try:
    from docx import Document as DocxDocument
    from docx.shared import Inches
    _HAS_DOCX = True
except ImportError:
    _HAS_DOCX = False


def _expand(path: str) -> str:
    return os.path.expanduser(path)


def create_document(name: str = None, template: str = None) -> str:
    if not _HAS_DOCX:
        raise ImportError("python-docx not installed. Run: pip install python-docx")

    doc = DocxDocument()
    if name:
        path = _expand(f"~/Documents/{name}.docx")
        doc.save(path)
        _open_in_word(path)
        return path
    else:
        path = _expand("~/Documents/New Document.docx")
        doc.save(path)
        _open_in_word(path)
        return path


def open_document(path: str):
    path = _expand(path)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Document not found: {path}")
    _open_in_word(path)


def _open_in_word(path: str):
    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = True
        word.Documents.Open(path)
    except Exception:
        os.startfile(path)


def set_text(path: str, text: str):
    if not _HAS_DOCX:
        raise ImportError("python-docx not installed")
    path = _expand(path)
    doc = DocxDocument(path)
    doc.add_paragraph(text)
    doc.save(path)


def export_pdf(path: str, output_path: str):
    path = _expand(path)
    output_path = _expand(output_path)
    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        doc = word.Documents.Open(path)
        doc.SaveAs(output_path, FileFormat=17)
        doc.Close()
    except Exception as e:
        raise RuntimeError(f"PDF export requires Microsoft Word: {e}")


def close_document():
    try:
        import win32com.client
        word = win32com.client.GetActiveObject("Word.Application")
        if word.Documents.Count > 0:
            word.ActiveDocument.Close(SaveChanges=0)
    except Exception:
        pass
