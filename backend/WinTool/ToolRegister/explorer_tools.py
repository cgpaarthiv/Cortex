from WinTool.Tools.explorer import (
    create_folder, list_folder, open_path,
    reveal_path, move_item, copy_item, delete_item,
)

TOOL_REGISTRY = {
    "explorer_create_folder": lambda args: create_folder(args["path"]),
    "explorer_list_folder":   lambda args: list_folder(args["path"]),
    "explorer_open":          lambda args: open_path(args["path"]),
    "explorer_reveal":        lambda args: reveal_path(args["path"]),
    "explorer_move_item":     lambda args: move_item(args["source"], args["destination"]),
    "explorer_copy_item":     lambda args: copy_item(args["source"], args["destination"]),
    "explorer_delete":        lambda args: delete_item(args["path"]),
}
