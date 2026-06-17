# Cortex

**A desktop AI assistant for Windows** — a Spotlight-style command bar that understands natural-language requests and acts on your machine: opening and editing Office documents, searching files, sending mail, controlling media and the browser, and managing your notes and tasks. It can also answer questions about your own notes using a local retrieval (RAG) index.

Summon it from anywhere with **Ctrl + Shift + Space**.

## Features

- 🪟 **Controls your Windows apps** — a tool layer (`WinTool`) that drives Word, Excel, PowerPoint, the file explorer, mail, browser, and media.
- 🧠 **Answers questions about your notes** — markdown notes are embedded and stored in a local ChromaDB index, so Cortex can retrieve and reason over them (RAG).
- ✅ **Notes & tasks** — a built-in markdown notes store and a task manager.
- 🔌 **Notion integration** — search your Notion workspace.
- 🤖 **Pluggable models** — run fully **local with Ollama**, or connect a cloud model (Groq, Gemini, or Anthropic) via one config file.
- 🎛️ **Spotlight UI** — a lightweight PyQt6 floating window with a system-tray icon.

## Architecture

```
Cortex
├── frontend/   PyQt6 Spotlight-style window (app.py)  ── talks to ──┐
│                                                                    │  HTTP :8000
├── backend/    FastAPI agent server (agent_server.py) ◀─────────────┘
│   ├── main.py            agent + model wiring
│   ├── rag/               note indexing & retrieval (ChromaDB + sentence-transformers)
│   ├── notion/            Notion search
│   └── WinTool/           Windows automation tools (Office, mail, browser, files, media, notes, tasks)
└── launch.py   one-command launcher (starts backend, waits, starts frontend)
```

Your data lives outside the repo, under your user folder:
`~/Documents/Cortex-Notes` (notes), `~/Documents/Cortex-Tasks` (tasks), `~/Documents/Cortex-RAG` (vector index).

## Getting started

Requires **Python 3.10+** on Windows.

```sh
# 1. Install dependencies
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt

# 2. Create your config from the template
copy backend\.agent_config.example.json backend\.agent_config.json
#    then edit it to choose a model (see below)

# 3. Launch (starts backend + frontend)
python launch.py
```

`setup.bat` automates steps 1–2 if you prefer.

## Configuration

Cortex reads `backend/.agent_config.json` (gitignored — your keys stay local). Set `active_model` to one of:

| `active_model` | Needs |
|---|---|
| `local` | [Ollama](https://ollama.com/) running locally with the model in `ollama_model` (default `llama3.2`) |
| `groq` | `groq_api_key` |
| `gemini` | `gemini_api_key` |
| `claude` | `anthropic_api_key` |

For the Notion tool, create `backend/.env` with `NOTION_TOKEN=secret_...`. For sending mail, fill in the `smtp` block.

> **Never commit real keys.** `.agent_config.json` and `.env` are gitignored by default; the repo only ships `.agent_config.example.json` with blank values.

## Usage

Run `python launch.py`, then press **Ctrl + Shift + Space** to open the command bar and type a request (e.g. *"summarise my Focus note"*, *"create a task to call the supplier tomorrow"*, *"open the latest spreadsheet in Downloads"*).
