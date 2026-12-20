from functools import lru_cache
from sentence_transformers import SentenceTransformer
from app.core.config import settings
@lru_cache(maxsize=1)
def get_embedding_model(): return SentenceTransformer(settings.embedding_model)
def embed_texts(texts: list[str]) -> list[list[float]]:
    return get_embedding_model().encode(texts, normalize_embeddings=True, show_progress_bar=False).tolist()
def embed_query(query: str) -> list[float]: return embed_texts([query])[0]
