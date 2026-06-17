"""
Notion search module.

Set NOTION_TOKEN in a .env file in the backend directory.
Optionally copy the full notion/ directory from the original ai-os-main project
to get semantic vector search with HNSW + Ollama embeddings.
"""

import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from notion_client import Client as NotionClient
    _HAS_NOTION = True
except ImportError:
    _HAS_NOTION = False

_client = None


def _get_client():
    global _client
    if _client is None:
        token = os.environ.get("NOTION_TOKEN", "")
        if not token:
            raise RuntimeError(
                "NOTION_TOKEN not set. Create backend/.env with: NOTION_TOKEN=secret_..."
            )
        _client = NotionClient(auth=token)
    return _client


def run_search(query: str) -> dict:
    if not _HAS_NOTION:
        return {"answer": "notion-client not installed. Run: pip install notion-client"}

    try:
        client = _get_client()
    except RuntimeError as e:
        return {"answer": str(e)}

    try:
        results = client.search(query=query, page_size=5).get("results", [])
        if not results:
            return {"answer": f"No Notion content found for: '{query}'"}

        lines = []
        for page in results:
            title = _extract_title(page)
            url = page.get("url", "")
            lines.append(f"- {title or 'Untitled'}" + (f" ({url})" if url else ""))

        answer = f"Found {len(results)} Notion result(s) for '{query}':\n" + "\n".join(lines)
        return {"answer": answer}
    except Exception as e:
        return {"answer": f"Notion search error: {e}"}


def _extract_title(page: dict) -> str:
    props = page.get("properties", {})
    for prop in props.values():
        if prop.get("type") == "title":
            parts = prop.get("title", [])
            if parts:
                return parts[0].get("plain_text", "")
    title_arr = page.get("title", [])
    if title_arr:
        return title_arr[0].get("plain_text", "")
    return ""
