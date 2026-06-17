from WinTool.Tools.mail import send_email, create_folder, list_emails

TOOL_REGISTRY = {
    "mail_send_email":    lambda args: send_email(args["to_address"], args["subject"], args["content"], args.get("sender")),
    "mail_create_folder": lambda args: create_folder(args["name"]),
    "mail_list_emails":   lambda args: list_emails(args.get("folder", "Inbox"), int(args.get("count", 10))),
}
