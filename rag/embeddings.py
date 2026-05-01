import numpy as np
from sentence_transformers import SentenceTransformer

_model = None

def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

def get_embedding(text: str) -> np.ndarray:
    return _get_model().encode(text, normalize_embeddings=True).astype(np.float32)

def get_embeddings_batch(texts: list) -> np.ndarray:
    return _get_model().encode(texts, normalize_embeddings=True, batch_size=32).astype(np.float32)
