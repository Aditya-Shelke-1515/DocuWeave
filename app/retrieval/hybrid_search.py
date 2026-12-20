from sqlalchemy.orm import Session
from app.core.config import settings
from app.ingestion.embeddings import embed_query
from app.retrieval.vector_search import vector_search
from app.retrieval.keyword_search import keyword_search
from app.retrieval.rrf import reciprocal_rank_fusion
from app.retrieval.reranker import rerank

def retrieve(db: Session, query: str) -> list[dict]:
    dense=vector_search(db,embed_query(query),settings.retrieval_candidates)
    sparse=keyword_search(db,query,settings.retrieval_candidates)
    return rerank(query,reciprocal_rank_fusion([dense,sparse]),settings.retrieval_top_k)
