import os
os.environ["AGENTS_DISABLE_TELEMETRY"] = "true"

import logging
logging.getLogger("openai.agents").setLevel(logging.ERROR)

import asyncio
import litellm
import json
import re
import time

from agents import Agent, Runner
from agents.extensions.models.litellm_model import LitellmModel

from WinTool.ToolRegister.browser_tools import TOOL_REGISTRY as BROWSER_TOOLS
from WinTool.ToolRegister.notes_tools import TOOL_REGISTRY as NOTES_TOOLS
from WinTool.ToolRegister.tasks_tools import TOOL_REGISTRY as TASKS_TOOLS
from WinTool.ToolRegister.mail_tools import TOOL_REGISTRY as MAIL_TOOLS
from WinTool.ToolRegister.office_tools import TOOL_REGISTRY as OFFICE_TOOLS
from WinTool.ToolRegister.explorer_tools import TOOL_REGISTRY as EXPLORER_TOOLS
from WinTool.ToolRegister.media_tools import TOOL_REGISTRY as MEDIA_TOOLS

TOOL_REGISTRY = {}
TOOL_REGISTRY.update(BROWSER_TOOLS)
TOOL_REGISTRY.update(NOTES_TOOLS)
TOOL_REGISTRY.update(TASKS_TOOLS)
TOOL_REGISTRY.update(MAIL_TOOLS)
TOOL_REGISTRY.update(OFFICE_TOOLS)
TOOL_REGISTRY.update(EXPLORER_TOOLS)
TOOL_REGISTRY.update(MEDIA_TOOLS)


from rag.retriever import answer_from_notes

litellm.disable_streaming_logging = True

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, ".agent_config.json")


def load_config() -> dict:
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    return {}


def save_config(cfg: dict):
    with open(CONFIG_PATH, "w") as f:
        json.dump(cfg, f, indent=2)


def build_model(model_type: str):
    cfg = load_config()

    if model_type == "claude":
        api_key = cfg.get("anthropic_api_key") or os.environ.get("ANTHROPIC_API_KEY", "")
        if not api_key:
            raise RuntimeError(
                "Anthropic API key not set. "
                "Open backend/.agent_config.json and add: \"anthropic_api_key\": \"sk-ant-...\""
            )
        return LitellmModel(model="anthropic/claude-sonnet-4-6", api_key=api_key)

    if model_type == "gemini":
        api_key = cfg.get("gemini_api_key", "")
        if not api_key:
            raise RuntimeError("Gemini API key not set in .agent_config.json")
        return LitellmModel(model="gemini/gemini-2.0-flash", api_key=api_key)

    if model_type == "groq":
        api_key = cfg.get("groq_api_key") or os.environ.get("GROQ_API_KEY", "")
        if not api_key:
            raise RuntimeError(
                "Groq API key not set. "
                "Open backend/.agent_config.json and add: \"groq_api_key\": \"gsk_...\""
            )
        return LitellmModel(model="groq/llama-3.3-70b-versatile", api_key=api_key)

    # "local" or "ollama" — both use local Ollama, full agent pipeline
    ollama_model = cfg.get("ollama_model", "llama3.2")
    return LitellmModel(
        model=f"ollama/{ollama_model}",
        base_url="http://localhost:11434",
        api_key=None,
    )


# ---------- Lazy agent initialisation ----------
# Agents are built on first request so the server starts even without an API key configured.

_winAgent = None
_workflowAgent = None
_routerAgent = None

_WIN_AGENT_INSTRUCTIONS = """
You are an agent that decides which Windows automation action to take.

You do NOT execute tools yourself.
Instead you output a SINGLE JSON OBJECT telling the Python runtime which tool to run.

PATH RULES:
- When the user says "Desktop", always use the path prefix "~/Desktop".
- Prefer "~/..." paths. Never guess absolute paths like C:\\Users\\someone\\.
- Use forward slashes or double-backslashes in paths.

======================
BROWSER TOOLS
======================
1.  browser_open_url       {"url": "<string>"}
2.  browser_search         {"query": "<string>"}
3.  browser_google_search  {"query": "<string>"}
4.  browser_new_tab        {"url": "<optional string>"}
5.  browser_reload         {}
6.  browser_back           {}
7.  browser_forward        {}
8.  browser_close_tab      {}
9.  browser_new_window     {}
10. browser_find_on_page   {"text": "<string>"}
11. browser_youtube_play   {"query": "<string>"}

======================
NOTES TOOLS
======================
11. notes_create_note   {"title": "<string>", "content": "<string>", "folder": "<optional, default Notes>"}
12. notes_list_notes    {"folder": "<optional>"}
13. notes_read_note     {"title": "<string>", "folder": "<optional>"}
14. notes_update_note   {"title": "<string>", "content": "<string>", "folder": "<optional>"}
15. notes_delete_note   {"title": "<string>", "folder": "<optional>"}
16. notes_create_folder {"folder_name": "<string>"}
17. notes_move_note     {"title": "<string>", "folder_name": "<string>", "source_folder": "<optional>"}

======================
TASKS TOOLS  (equivalent of Reminders)
======================
18. tasks_create_list   {"name": "<string>"}
19. tasks_delete_list   {"name": "<string>"}
20. tasks_add_task      {"list_name": "<string>", "title": "<string>", "notes": "<optional>", "due_date": "<optional>"}
21. tasks_complete_task {"list_name": "<string>", "title": "<string>"}
22. tasks_list_tasks    {"list_name": "<string>"}
23. tasks_delete_task   {"list_name": "<string>", "title": "<string>"}

======================
MAIL TOOLS
======================
24. mail_send_email    {"to_address": "<string>", "subject": "<string>", "content": "<string>", "sender": "<optional>"}
25. mail_create_folder {"name": "<string>"}
26. mail_list_emails   {"folder": "<optional, default Inbox>", "count": "<optional int>"}

======================
WORD TOOLS
======================
27. word_create_document {"name": "<optional string>", "template": "<optional>"}
28. word_open_document   {"path": "<string>"}
29. word_set_text        {"path": "<string>", "text": "<string>"}
30. word_export_pdf      {"path": "<string>", "output_path": "<string>"}
31. word_close_document  {}

======================
EXCEL TOOLS
======================
32. excel_create_workbook {"name": "<optional string>"}
33. excel_open_workbook   {"path": "<string>"}
34. excel_add_sheet       {"path": "<string>", "name": "<string>"}
35. excel_delete_sheet    {"path": "<string>", "name": "<string>"}
36. excel_set_cell        {"path": "<string>", "sheet": "<string>", "cell": "<string>", "value": "<string>"}
37. excel_get_cell        {"path": "<string>", "sheet": "<string>", "cell": "<string>"}
38. excel_close_workbook  {}

======================
POWERPOINT TOOLS
======================
39. powerpoint_create_presentation {"theme": "<optional>", "name": "<optional>"}
40. powerpoint_open_presentation   {"path": "<string>"}
41. powerpoint_add_slide           {"title": "<optional>", "content": "<optional>", "path": "<optional>"}
42. powerpoint_save                {"output_path": "<optional>"}
43. powerpoint_close               {}

======================
FILE EXPLORER TOOLS
======================
44. explorer_create_folder {"path": "<string>"}
45. explorer_list_folder   {"path": "<string>"}
46. explorer_open          {"path": "<string>"}
47. explorer_reveal        {"path": "<string>"}
48. explorer_move_item     {"source": "<string>", "destination": "<string>"}
49. explorer_copy_item     {"source": "<string>", "destination": "<string>"}
50. explorer_delete        {"path": "<string>"}

======================
MEDIA TOOLS
======================
51. media_play           {}
52. media_pause          {}
53. media_play_pause     {}
54. media_next_track     {}
55. media_previous_track {}
56. media_stop           {}
57. media_volume_up      {}
58. media_volume_down    {}
59. media_mute           {}
60. media_open_file      {"file_path": "<string>"}
61. media_open_spotify   {}

======================
RESPONSE FORMAT
======================
Output ONLY a single JSON object, no backticks, no extra text:

{
  "tool": "<tool_name or null>",
  "args": { ... },
  "message": "<what to tell the user after running the tool>"
}

Examples:
- User: "Search for Python tutorials"
  {"tool":"browser_search","args":{"query":"Python tutorials"},"message":"Searching for Python tutorials in your browser."}

- User: "Create a note called Meeting Notes"
  {"tool":"notes_create_note","args":{"title":"Meeting Notes","content":""},"message":"Created note 'Meeting Notes'."}

- User: "Play next song"
  {"tool":"media_next_track","args":{},"message":"Skipping to next track."}

- User: "Create a folder called Projects on Desktop"
  {"tool":"explorer_create_folder","args":{"path":"~/Desktop/Projects"},"message":"Created folder 'Projects' on Desktop."}

STRICT RULES:
- Output ONLY valid JSON. No markdown fences. No extra keys.
- If no tool fits, use: {"tool": null, "args": {}, "message": "your answer here"}
"""

_WORKFLOW_AGENT_INSTRUCTIONS = """
You are a Workflow Planning Agent for multi-step Windows automation tasks.

Respond with ONLY a single JSON object, no backticks, no extra text:

{
  "steps": [
    {
      "id": 1,
      "agent": "winAgent",
      "description": "<short explanation>",
      "query": "<exact prompt to send to winAgent>",
      "store_as": "<optional key to store result>"
    }
  ]
}

RULES:
- Every step must use "winAgent". There is no notionAgent.
- Use winAgent for everything: browser, notes, tasks, mail, files, media, Office apps, YouTube.
- For YouTube: query must say "play X on youtube".
- For notes: query must say "create a note called X with content Y".
- If a later step needs data from an earlier step, use store_as on the earlier step and reference it as {{key}}.
- Steps must be ordered logically. One clear action per step.
- Output ONLY the JSON plan, no commentary.

EXAMPLE — "play lofi on youtube and create a note called Focus":
{
  "steps": [
    {"id": 1, "agent": "winAgent", "description": "Play lofi on YouTube", "query": "play lofi on youtube"},
    {"id": 2, "agent": "winAgent", "description": "Create note called Focus", "query": "create a note called Focus with content focus session started"}
  ]
}
"""

_ROUTER_AGENT_INSTRUCTIONS = """
You are a routing classifier. Reply with EXACTLY ONE word — nothing else.

The word must be one of: winAgent, workflowAgent, ragAgent

RULES:

- Reply "ragAgent" when the user is ASKING A QUESTION about their notes or asking you to find/recall/summarise information from their notes.
  Examples: "what did I write about X", "find my notes on X", "search my notes for X",
            "what's in my note about X", "tell me about X from my notes",
            "summarise my notes on X", "do I have any notes about X"

- Reply "workflowAgent" when the request contains TWO OR MORE separate actions.
  Look for words like: "and then", "after that", "also".
  Examples: "play music and create a note", "open youtube then search google"

- Reply "winAgent" for everything else — any single Windows action.
  Examples: search web, open app, create note, add task, play youtube, create folder.

EXAMPLES:
"search for AI news" -> winAgent
"create a note called Test" -> winAgent
"play lofi on youtube and create a note" -> workflowAgent
"what did I write about my meeting?" -> ragAgent
"find my notes about python" -> ragAgent
"do I have any notes on the project?" -> ragAgent
"search my notes for budget" -> ragAgent

Reply with ONE word only. No punctuation. No explanation.
"""


def _get_agents():
    global _winAgent, _workflowAgent, _routerAgent
    if _winAgent is None:
        cfg = load_config()
        m = build_model(cfg.get("active_model", "local"))
        _winAgent      = Agent(name="winAgent",      instructions=_WIN_AGENT_INSTRUCTIONS,      model=m)
        _workflowAgent = Agent(name="workflowAgent", instructions=_WORKFLOW_AGENT_INSTRUCTIONS, model=m)
        _routerAgent   = Agent(name="routerAgent",   instructions=_ROUTER_AGENT_INSTRUCTIONS,   model=m)
    return _winAgent, _workflowAgent, _routerAgent


# ---------- Helpers ----------

def fill_placeholders(text: str, artifacts: dict) -> str:
    def _repl(match):
        key = match.group(1).strip()
        return str(artifacts.get(key, ""))
    return re.sub(r"\{\{([^{}]+)\}\}", _repl, text or "")


def _is_rules_mode() -> bool:
    # "rules" = rule-based parser only, no LLM. Everything else uses the full agent pipeline.
    return load_config().get("active_model", "local") == "rules"


def _execute_tool(data: dict) -> str:
    tool_name = data.get("tool")
    message   = data.get("message") or ""
    if tool_name is None:
        return message
    tool_func = TOOL_REGISTRY.get(tool_name)
    if not tool_func:
        return f"Unknown tool: {tool_name}"
    tool_result = tool_func(data.get("args") or {})
    if tool_result is not None and str(tool_result) != message:
        return f"{message}\n{tool_result}" if message else str(tool_result)
    return message


async def _run_with_retry(agent, query: str, max_retries: int = 3):
    """Run an agent with exponential backoff on rate-limit errors."""
    delay = 5
    for attempt in range(max_retries):
        try:
            return await Runner.run(agent, query)
        except Exception as e:
            msg = str(e).lower()
            if "rate" in msg or "429" in msg or "quota" in msg:
                if attempt < max_retries - 1:
                    await asyncio.sleep(delay)
                    delay *= 2
                    continue
            raise
    raise RuntimeError("Max retries exceeded due to rate limiting.")


async def run_win_tool_from_query(query: str) -> str:
    if _is_rules_mode():
        from local_parser import parse_command
        return _execute_tool(parse_command(query))

    winAgent, _, _ = _get_agents()
    result = await _run_with_retry(winAgent, query)
    raw = (result.final_output or "").strip()
    if not raw:
        return "No response from winAgent."
    try:
        return _execute_tool(json.loads(raw))
    except json.JSONDecodeError:
        return raw


# ---------- Main entry point ----------

async def main(query: str) -> str:
    if _is_rules_mode():
        from local_parser import parse_command
        return _execute_tool(parse_command(query))

    winAgent, workflowAgent, routerAgent = _get_agents()

    routing_result = await _run_with_retry(routerAgent, query)
    raw_route = (routing_result.final_output or "").strip().lower()
    if "workflow" in raw_route:
        agent_name = "workflowagent"
    elif "rag" in raw_route:
        agent_name = "ragagent"
    else:
        agent_name = "winagent"

    # ---- Workflow mode ----
    if agent_name == "workflowagent":
        plan_result = await _run_with_retry(workflowAgent, query)
        raw_plan = (plan_result.final_output or "").strip()
        if not raw_plan:
            return "Workflow agent returned empty plan."
        try:
            plan = json.loads(raw_plan)
        except json.JSONDecodeError as e:
            return f"Workflow plan JSON error: {e}"

        steps = plan.get("steps", [])
        if not steps:
            return "Workflow returned no steps."

        output_lines = []
        artifacts = {}

        for step in steps:
            step_id   = step.get("id")
            step_desc = step.get("description", "")
            step_query = step.get("query", "")
            store_as  = step.get("store_as")

            output_lines.append(f"Step {step_id}: {step_desc}")
            resolved_query = fill_placeholders(step_query, artifacts)

            try:
                result = await run_win_tool_from_query(resolved_query)
                if store_as:
                    artifacts[store_as] = result
                output_lines.append(result)
            except Exception as e:
                output_lines.append(f"Step failed: {e}")

        output_lines.append("Done.")
        return "\n".join(output_lines)

    # ---- RAG — question about notes ----
    if agent_name == "ragagent":
        return await answer_from_notes(query, load_config())

    # ---- Single action ----
    return await run_win_tool_from_query(query)


if __name__ == "__main__":
    async def _loop():
        print("Cortex — type 'exit' to quit\n")
        while True:
            cfg = load_config()
            print(f"[model: {cfg.get('active_model', 'local')}]")
            q = input("You: ").strip()
            if q.lower() == "exit":
                break
            try:
                response = await main(q)
                print(f"AI: {response}\n")
            except Exception as e:
                print(f"Error: {e}\n")

    asyncio.run(_loop())
