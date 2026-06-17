"""
RAG Indexer
Scans ~/Documents/Cortex-Notes/ for .md files, embeds them with
sentence-transformers and stores them in a local ChromaDB collection.
"""

import os
import chromadb
from chromadb.utils import embedding_functions

NOTES_ROOT  = os.path.expanduser("~/Documents/Cortex-Notes")
CHROMA_PATH = os.path.expanduser("~/Documents/Cortex-RAG")


def _collection():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    return client.get_or_create_collection("notes", embedding_function=ef)


def index_notes() -> int:
    """Index (or re-index) all notes. Returns total doc count."""
    collection = _collection()
    indexed = 0
    for root, _, files in os.walk(NOTES_ROOT):
        for fname in files:
            if not fname.endswith(".md"):
                continue
            fpath = os.path.join(root, fname)
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                if not content:
                    continue
                doc_id = fpath.replace("\\", "/")
                title  = fname.replace(".md", "")
                folder = os.path.basename(root)
                collection.upsert(
                    documents=[content],
                    ids=[doc_id],
                    metadatas=[{"title": title, "folder": folder, "path": fpath}],
                )
                indexed += 1
            except Exception:
                pass
    return collection.count()


def search_notes(query: str, n_results: int = 3) -> list[dict]:
    """
    Search notes for query. Auto-indexes if collection is empty.
    Returns list of {"title": ..., "folder": ..., "content": ...}
    """
    collection = _collection()
    if collection.count() == 0:
        index_notes()
    count = collection.count()
    if count == 0:
        return []
    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, count),
    )
    hits = []
    docs  = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    for doc, meta in zip(docs, metas):
        hits.append({
            "title":   meta.get("title", "Untitled"),
            "folder":  meta.get("folder", ""),
            "content": doc,
        })
    return hits
