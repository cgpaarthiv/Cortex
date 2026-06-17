from WinTool.Tools.word import (
    create_document as word_create, open_document as word_open,
    set_text as word_set_text, export_pdf as word_export_pdf, close_document as word_close,
)
from WinTool.Tools.excel import (
    create_workbook, open_workbook, add_sheet, delete_sheet,
    set_cell, get_cell, close_workbook,
)
from WinTool.Tools.powerpoint import (
    create_presentation, open_presentation, add_slide,
    save_presentation, close_presentation,
)

TOOL_REGISTRY = {
    # Word
    "word_create_document": lambda args: word_create(args.get("name"), args.get("template")),
    "word_open_document":   lambda args: word_open(args["path"]),
    "word_set_text":        lambda args: word_set_text(args["path"], args["text"]),
    "word_export_pdf":      lambda args: word_export_pdf(args["path"], args["output_path"]),
    "word_close_document":  lambda args: word_close(),

    # Excel
    "excel_create_workbook": lambda args: create_workbook(args.get("name")),
    "excel_open_workbook":   lambda args: open_workbook(args["path"]),
    "excel_add_sheet":       lambda args: add_sheet(args["path"], args["name"]),
    "excel_delete_sheet":    lambda args: delete_sheet(args["path"], args["name"]),
    "excel_set_cell":        lambda args: set_cell(args["path"], args["sheet"], args["cell"], args["value"]),
    "excel_get_cell":        lambda args: get_cell(args["path"], args["sheet"], args["cell"]),
    "excel_close_workbook":  lambda args: close_workbook(),

    # PowerPoint
    "powerpoint_create_presentation": lambda args: create_presentation(args.get("theme"), args.get("name")),
    "powerpoint_open_presentation":   lambda args: open_presentation(args["path"]),
    "powerpoint_add_slide":           lambda args: add_slide(args.get("title", ""), args.get("content", ""), args.get("path")),
    "powerpoint_save":                lambda args: save_presentation(args.get("output_path")),
    "powerpoint_close":               lambda args: close_presentation(),
}
