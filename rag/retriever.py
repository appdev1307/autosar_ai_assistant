import pickle
import numpy as np
from rag.embeddings import get_embedding
from config import VECTOR_DB_PATH

_store = None

def _load():
    global _store
    if _store is None:
        with open(VECTOR_DB_PATH, "rb") as f:
            _store = pickle.load(f)

def retrieve(query: str, k: int = 5, chipset_filter: str = None) -> list:
    _load()
    docs = _store["docs"]
    embs = _store["embeddings"]          # (N, 384) normalized float32

    q_emb = get_embedding(query)         # (384,) normalized
    scores = embs @ q_emb                # cosine similarity, shape (N,)
    ranked = np.argsort(scores)[::-1]    # descending

    chipset_results = []
    general_results = []

    for idx in ranked:
        doc = docs[idx]
        text = doc["text"]
        source = doc.get("source", "")

        if chipset_filter and chipset_filter.lower() in source.lower():
            chipset_results.append(text)
        else:
            general_results.append(text)

        if len(chipset_results) + len(general_results) >= k * 3:
            break

    return (chipset_results + general_results)[:k]
