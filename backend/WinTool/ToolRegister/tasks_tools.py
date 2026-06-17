from WinTool.Tools.tasks import (
    create_list, delete_list, add_task,
    complete_task, list_tasks, delete_task,
)

TOOL_REGISTRY = {
    "tasks_create_list":    lambda args: create_list(args["name"]),
    "tasks_delete_list":    lambda args: delete_list(args["name"]),
    "tasks_add_task":       lambda args: add_task(args["list_name"], args["title"], args.get("notes", ""), args.get("due_date", "")),
    "tasks_complete_task":  lambda args: complete_task(args["list_name"], args["title"]),
    "tasks_list_tasks":     lambda args: list_tasks(args["list_name"]),
    "tasks_delete_task":    lambda args: delete_task(args["list_name"], args["title"]),
}
