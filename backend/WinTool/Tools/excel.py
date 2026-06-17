"""
EXCEL TOOLS (Windows)

Uses openpyxl for spreadsheet operations.
Opens files with Excel if installed, otherwise with the default app.
"""

import os

try:
    import openpyxl
    _HAS_OPENPYXL = True
except ImportError:
    _HAS_OPENPYXL = False


def _expand(path: str) -> str:
    return os.path.expanduser(path)


def create_workbook(name: str = None) -> str:
    if not _HAS_OPENPYXL:
        raise ImportError("openpyxl not installed. Run: pip install openpyxl")
    wb = openpyxl.Workbook()
    path = _expand(f"~/Documents/{name or 'New Workbook'}.xlsx")
    wb.save(path)
    os.startfile(path)
    return path


def open_workbook(path: str):
    path = _expand(path)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Workbook not found: {path}")
    os.startfile(path)


def add_sheet(path: str, name: str):
    if not _HAS_OPENPYXL:
        raise ImportError("openpyxl not installed")
    path = _expand(path)
    wb = openpyxl.load_workbook(path)
    if name not in wb.sheetnames:
        wb.create_sheet(name)
    wb.save(path)


def delete_sheet(path: str, name: str):
    if not _HAS_OPENPYXL:
        raise ImportError("openpyxl not installed")
    path = _expand(path)
    wb = openpyxl.load_workbook(path)
    if name in wb.sheetnames:
        del wb[name]
    wb.save(path)


def set_cell(path: str, sheet: str, cell: str, value: str):
    if not _HAS_OPENPYXL:
        raise ImportError("openpyxl not installed")
    path = _expand(path)
    wb = openpyxl.load_workbook(path)
    ws = wb[sheet] if sheet in wb.sheetnames else wb.active
    ws[cell] = value
    wb.save(path)


def get_cell(path: str, sheet: str, cell: str) -> str:
    if not _HAS_OPENPYXL:
        raise ImportError("openpyxl not installed")
    path = _expand(path)
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[sheet] if sheet in wb.sheetnames else wb.active
    return str(ws[cell].value)


def close_workbook():
    try:
        import win32com.client
        excel = win32com.client.GetActiveObject("Excel.Application")
        if excel.Workbooks.Count > 0:
            excel.ActiveWorkbook.Close(SaveChanges=False)
    except Exception:
        pass
