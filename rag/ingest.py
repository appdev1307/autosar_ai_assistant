import os, sys, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.embeddings import get_embeddings_batch
from config import VECTOR_DB_PATH

def load_docs(folder="data"):
    results = []
    for root, _, files in os.walk(folder):
        for fname in sorted(files):
            if not fname.endswith(".txt"):
                continue
            path = os.path.join(root, fname)
            rel = os.path.relpath(path, folder)
            with open(path, encoding="utf-8") as f:
                results.append((f.read(), rel))
    return results

def chunk(text, size=150, overlap=30):
    words = text.split()
    chunks = []
    step = size - overlap
    for i in range(0, len(words), step):
        c = " ".join(words[i : i + size])
        if c:
            chunks.append(c)
    return chunks

def build(data_folder="data"):
    docs = []
    texts = []

    for raw_text, source in load_docs(data_folder):
        for c in chunk(raw_text):
            docs.append({"text": c, "source": source})
            texts.append(c)

    print(f"Embedding {len(texts)} chunks ...")
    embs = get_embeddings_batch(texts)  # shape (N, 384), already L2-normalized

    # Save as plain numpy — no faiss dependency at runtime
    store = {"docs": docs, "embeddings": embs}
    with open(VECTOR_DB_PATH, "wb") as f:
        pickle.dump(store, f)

    print(f"Built index: {len(docs)} chunks, dim={embs.shape[1]}. Saved to {VECTOR_DB_PATH}")

if __name__ == "__main__":
    build()
