from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.ingestion.embeddings import embed_query
from app.retrieval.vector_search import vector_search
from app.retrieval.keyword_search import keyword_search
from app.retrieval.rrf import reciprocal_rank_fusion
from app.retrieval.reranker import rerank


def retrieve(db: Session, query: str) -> list[dict]:
    dense = vector_search(
        db, embed_query(query), settings.retrieval_candidates
    )

    sparse = keyword_search(
        db, query, settings.retrieval_candidates
    )

    ranked = rerank(
        query,
        reciprocal_rank_fusion([dense, sparse]),
        settings.retrieval_top_k
    )

    if not ranked:
        return []

    selected_ids = {
        (item["document_id"], item["chunk_index"])
        for item in ranked
    }

    expanded = {}

    for item in ranked:
        expanded[item["id"]] = {
            **item,
            "is_expanded_context": False
        }

    for item in ranked[:2]:
        stmt = text("""
            SELECT id, document_id, chunk_index, page_number,
                   content, metadata_json
            FROM document_chunks
            WHERE document_id = :document_id
              AND chunk_index BETWEEN :previous AND :next
            ORDER BY chunk_index
        """)

        rows = db.execute(
            stmt,
            {
                "document_id": item["document_id"],
                "previous": max(0, item["chunk_index"] - 1),
                "next": item["chunk_index"] + 1
            }
        ).mappings().all()

        for row in rows:
            chunk = dict(row)

            if chunk["id"] not in expanded:
                expanded[chunk["id"]] = {
                    **chunk,
                    "is_expanded_context": True
                }

    return sorted(
        expanded.values(),
        key=lambda x: (
            x["document_id"],
            x["chunk_index"]
        )
    )