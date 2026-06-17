"""
MAIL TOOLS (Windows)

Tries Outlook COM automation first; falls back to SMTP (configure in .agent_config.json).
"""

import os
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".agent_config.json")


def _load_config() -> dict:
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _try_outlook(to_address: str, subject: str, content: str, sender: str = None) -> bool:
    try:
        import win32com.client
        outlook = win32com.client.Dispatch("Outlook.Application")
        mail = outlook.CreateItem(0)
        mail.To = to_address
        mail.Subject = subject
        mail.Body = content
        if sender:
            mail.SentOnBehalfOfName = sender
        mail.Send()
        return True
    except Exception:
        return False


def send_email(to_address: str, subject: str, content: str, sender: str = None):
    if _try_outlook(to_address, subject, content, sender):
        return

    cfg = _load_config()
    smtp_cfg = cfg.get("smtp", {})
    host = smtp_cfg.get("host", "smtp.gmail.com")
    port = smtp_cfg.get("port", 587)
    username = smtp_cfg.get("username", "")
    password = smtp_cfg.get("password", "")

    if not username or not password:
        raise RuntimeError(
            "Outlook not found and no SMTP credentials configured. "
            "Edit backend/.agent_config.json and fill in the 'smtp' section."
        )

    msg = MIMEMultipart()
    msg["From"] = sender or username
    msg["To"] = to_address
    msg["Subject"] = subject
    msg.attach(MIMEText(content, "plain"))

    with smtplib.SMTP(host, port) as server:
        server.starttls()
        server.login(username, password)
        server.send_message(msg)


def create_folder(name: str):
    try:
        import win32com.client
        outlook = win32com.client.Dispatch("Outlook.Application")
        ns = outlook.GetNamespace("MAPI")
        inbox = ns.GetDefaultFolder(6)
        inbox.Folders.Add(name)
    except Exception as e:
        raise RuntimeError(f"Outlook folder creation failed: {e}")


def list_emails(folder_name: str = "Inbox", count: int = 10) -> list:
    try:
        import win32com.client
        outlook = win32com.client.Dispatch("Outlook.Application")
        ns = outlook.GetNamespace("MAPI")
        inbox = ns.GetDefaultFolder(6)
        if folder_name.lower() != "inbox":
            inbox = inbox.Folders[folder_name]
        messages = inbox.Items
        messages.Sort("[ReceivedTime]", True)
        result = []
        for i, msg in enumerate(messages):
            if i >= count:
                break
            result.append({"subject": msg.Subject, "sender": msg.SenderName, "received": str(msg.ReceivedTime)})
        return result
    except Exception as e:
        raise RuntimeError(f"Could not list emails: {e}")
