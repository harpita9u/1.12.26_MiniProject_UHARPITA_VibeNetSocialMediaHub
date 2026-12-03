import logging
import numpy as np
from flask import current_app
from app.services.supabase_client import get_supabase_admin

logger = logging.getLogger(__name__)

_model_instance = None
_model_load_attempted = False


def _get_embedding_model():
    global _model_instance, _model_load_attempted
    if _model_load_attempted:
        return _model_instance
    _model_load_attempted = True
    try:
        from sentence_transformers import SentenceTransformer

        model_name = current_app.config.get("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        _model_instance = SentenceTransformer(model_name)
        logger.info("Loaded SentenceTransformer model: %s", model_name)
    except Exception as exc:
        logger.warning("SentenceTransformer unavailable (%s); semantic search will use lexical fallback.", exc)
        _model_instance = None
    return _model_instance


def generate_embedding(text: str) -> list[float] | None:
    """Generate a 384-dim normalized embedding vector using SentenceTransformers."""
    if not text or not text.strip():
        return None
    model = _get_embedding_model()
    if model is None:
        return None
    vec = model.encode(text.strip(), normalize_embeddings=True)
    return vec.tolist() if isinstance(vec, np.ndarray) else list(vec)


def store_post_embedding(post_id: str, text: str):
    """Compute and upsert the embedding for a Thought in post_embeddings."""
    try:
        vec = generate_embedding(text)
        if vec is None:
            return
        sb = get_supabase_admin()
        model_name = current_app.config.get("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        sb.table("post_embeddings").upsert({
            "post_id": post_id,
            "embedding": vec,
            "model_name": model_name,
        }).execute()
    except Exception as exc:
        logger.warning("Could not store embedding for post %s: %s", post_id, exc)
