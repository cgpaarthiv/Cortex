"""
RAG Retriever
Retrieves relevant notes and uses the local LLM to answer questions about them.
"""

import os
import litellm
from rag.indexer import search_notes, index_notes


def _build_model_kwargs(cfg: dict) -> dict:
    model_type = cfg.get("active_model", "local")
    if model_type == "groq":
        return {
            "model":   "groq/llama-3.3-70b-versatile",
            "api_key": cfg.get("groq_api_key") or os.environ.get("GROQ_API_KEY", ""),
        }
    if model_type == "gemini":
        return {
            "model":   "gemini/gemini-2.0-flash",
            "api_key": cfg.get("gemini_api_key", ""),
        }
    if model_type == "claude":
        return {
            "model":   "anthropic/claude-sonnet-4-6",
            "api_key": cfg.get("anthropic_api_key") or os.environ.get("ANTHROPIC_API_KEY", ""),
        }
    # default: local Ollama
    ollama_model = cfg.get("ollama_model", "llama3.2")
    return {
        "model":    f"ollama/{ollama_model}",
        "api_base": "http://localhost:11434",
        "api_key":  "ollama",
    }


async def answer_from_notes(query: str, cfg: dict) -> str:
    """Re-index notes, retrieve top matches, ask the LLM to answer."""
    # Always re-index so new notes are picked up
    index_notes()

    hits = search_notes(query, n_results=4)
    if not hits:
        return "I couldn't find any notes relevant to that question. Try creating some notes first."

    # Build context block
    context_parts = []
    for h in hits:
        header = f"[{h['folder']} / {h['title']}]"
        context_parts.append(f"{header}\n{h['content']}")
    context = "\n\n---\n\n".join(context_parts)

    prompt = f"""You are a helpful personal assistant. The user has asked a question about their personal notes.
Use ONLY the notes provided below to answer. Be concise and direct.
If the answer is not in the notes, say "I don't have that information in your notes."

--- NOTES START ---
{context}
--- NOTES END ---

Question: {query}
Answer:"""

    kwargs = _build_model_kwargs(cfg)
    try:
        response = await litellm.acompletion(
            messages=[{"role": "user", "content": prompt}],
            **kwargs,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"RAG error: {e}"
