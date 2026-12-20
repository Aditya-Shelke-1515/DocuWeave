from functools import lru_cache
from sentence_transformers import CrossEncoder
from app.core.config import settings
@lru_cache(maxsize=1)
def get_reranker(): return CrossEncoder(settings.reranker_model)
def rerank(query: str, candidates: list[dict], top_k: int|None=None) -> list[dict]:
    if not candidates: return []
    scores=get_reranker().predict([(query,x["content"]) for x in candidates])
    ranked=sorted([{**x,"reranker_score":float(s)} for x,s in zip(candidates,scores)],key=lambda x:x["reranker_score"],reverse=True)
    return ranked[:top_k or settings.retrieval_top_k]
