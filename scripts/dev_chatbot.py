"""Workspace-local Flask chatbot API for Cloud Agent development."""

from __future__ import annotations

import json
import logging
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

FRAMEWORK_ROOT = os.environ.get("FRAMEWORK_ROOT", "/workspace/framework")
ENV_PATH = os.path.join(FRAMEWORK_ROOT, "test", "env.txt")
INDEX_PATH = os.path.join(FRAMEWORK_ROOT, "documents", "inferyx_faiss_index")
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
PORT = int(os.environ.get("CHATBOT_PORT", "5005"))

load_dotenv(ENV_PATH)
load_dotenv("/workspace/.env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is required. Add it to environment secrets or framework/test/env.txt")

logging.info("Loading embedding model and FAISS index...")
embedding_model = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
db = FAISS.load_local(INDEX_PATH, embedding_model, allow_dangerous_deserialization=True)
llm = ChatGroq(groq_api_key=GROQ_API_KEY, model="llama-3.1-8b-instant")

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/launch_chatbot", methods=["POST"])
def launch_chatbot():
    try:
        data = request.get_json(silent=True) or {}
        question = (data.get("question") or "").strip()
        if not question:
            return jsonify({"error": "Question is required"}), 400

        docs = db.similarity_search(question, k=3)
        context = "\n\n".join(doc.page_content for doc in docs)
        sources = sorted({doc.metadata.get("url", "") for doc in docs if doc.metadata.get("url")})

        prompt = (
            "You are a helpful assistant that helps users understand Inferyx documentation.\n\n"
            f"Context:\n{context}\n\n"
            f"Question:\n{question}\n\n"
            "Answer clearly and concisely:"
        )

        response = llm.invoke(prompt)
        return jsonify(
            {
                "status": "success",
                "question": question,
                "answer": response.content.strip(),
                "sources": sources,
            }
        ), 200
    except Exception as exc:
        logging.exception("Error in chatbot")
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    logging.info("Starting dev chatbot on http://0.0.0.0:%s", PORT)
    app.run(host="0.0.0.0", port=PORT)
