import logging
import threading
from fastapi import FastAPI
from pydantic import BaseModel
from main import main

log = logging.getLogger("uvicorn.error")


def _warmup_rag():
    """Pre-load the sentence-transformers model and index existing notes in background."""
    try:
        from rag.indexer import index_notes
        count = index_notes()
        log.info(f"RAG: indexed {count} notes.")
    except Exception as e:
        log.warning(f"RAG warmup skipped: {e}")


app = FastAPI(title="Cortex Backend")

# Fire-and-forget background warmup — does NOT block server startup
threading.Thread(target=_warmup_rag, daemon=True).start()


class Query(BaseModel):
    text: str


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/query")
async def run_agent(q: Query):
    try:
        response = await main(q.text)
        return {"status": "ok", "response": response}
    except Exception as e:
        return {"status": "error", "error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("agent_server:app", host="127.0.0.1", port=8000, reload=False)
