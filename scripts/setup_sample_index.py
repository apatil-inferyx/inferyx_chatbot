"""Create a small local FAISS index for development and Cloud Agent validation."""

from __future__ import annotations

import os

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

FRAMEWORK_ROOT = os.environ.get("FRAMEWORK_ROOT", "/workspace/framework")
DOCS_PATH = os.path.join(FRAMEWORK_ROOT, "documents")
INDEX_PATH = os.path.join(DOCS_PATH, "inferyx_faiss_index")
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

SAMPLE_DOCS = [
    Document(
        page_content=(
            "Inferyx is a data science and machine learning platform that helps teams "
            "build, deploy, and monitor predictive models at scale."
        ),
        metadata={
            "title": "Inferyx Overview",
            "url": "https://inferyx.atlassian.net/wiki/spaces/IID/pages/overview",
            "source": "https://inferyx.atlassian.net/wiki/spaces/IID/pages/overview",
        },
    ),
    Document(
        page_content=(
            "A datapod is Inferyx's logical container for structured datasets. Each datapod "
            "has a name, schema, and primary key used for downstream pipelines."
        ),
        metadata={
            "title": "Datapods",
            "url": "https://inferyx.atlassian.net/wiki/spaces/IID/pages/datapods",
            "source": "https://inferyx.atlassian.net/wiki/spaces/IID/pages/datapods",
        },
    ),
    Document(
        page_content=(
            "Inferyx pipelines connect data preparation, feature engineering, model training, "
            "and deployment steps into reproducible workflows."
        ),
        metadata={
            "title": "Pipelines",
            "url": "https://inferyx.atlassian.net/wiki/spaces/IID/pages/pipelines",
            "source": "https://inferyx.atlassian.net/wiki/spaces/IID/pages/pipelines",
        },
    ),
]


def main() -> None:
    os.makedirs(DOCS_PATH, exist_ok=True)

    if os.path.exists(INDEX_PATH):
        print(f"Sample FAISS index already exists at {INDEX_PATH}")
        return

    print(f"Building sample FAISS index at {INDEX_PATH} ...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
    db = FAISS.from_documents(SAMPLE_DOCS, embeddings)
    db.save_local(INDEX_PATH)
    print("Sample FAISS index created.")


if __name__ == "__main__":
    main()
