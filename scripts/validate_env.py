"""Validate installed dependencies and local vector search without external API calls."""

from __future__ import annotations

import os
import sys

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

FRAMEWORK_ROOT = os.environ.get("FRAMEWORK_ROOT", "/workspace/framework")
INDEX_PATH = os.path.join(FRAMEWORK_ROOT, "documents", "inferyx_faiss_index")
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main() -> None:
    if not os.path.exists(INDEX_PATH):
        raise SystemExit(f"Missing FAISS index at {INDEX_PATH}")

    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
    db = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
    docs = db.similarity_search("What is a datapod?", k=1)

    if not docs:
        raise SystemExit("Vector search returned no documents")

    preview = docs[0].page_content[:80]
    print(f"Vector search OK: {preview!r}")
    print("Environment validation passed (local index + embeddings).")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Environment validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
