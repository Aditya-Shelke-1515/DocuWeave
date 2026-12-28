
from sqlalchemy import text
from sqlalchemy.orm import Session


def keyword_search(db: Session, query: str, limit: int = 20) -> list[dict]:
    stmt = text("""
        WITH search_query AS (
            SELECT
                websearch_to_tsquery('english', :query) AS strict_query,
                websearch_to_tsquery(
                    'english',
                    regexp_replace(:query, '[[:space:]]+', ' OR ', 'g')
                ) AS fallback_query
        ),
        strict_results AS (
            SELECT
                dc.id,
                dc.document_id,
                dc.chunk_index,
                dc.page_number,
                dc.content,
                dc.metadata_json,
                ts_rank_cd(
                    to_tsvector('english', dc.content),
                    sq.strict_query
                ) AS keyword_score
            FROM document_chunks dc
            CROSS JOIN search_query sq
            WHERE to_tsvector('english', dc.content) @@ sq.strict_query
        ),
        fallback_results AS (
            SELECT
                dc.id,
                dc.document_id,
                dc.chunk_index,
                dc.page_number,
                dc.content,
                dc.metadata_json,
                ts_rank_cd(
                    to_tsvector('english', dc.content),
                    sq.fallback_query
                ) AS keyword_score
            FROM document_chunks dc
            CROSS JOIN search_query sq
            WHERE to_tsvector('english', dc.content) @@ sq.fallback_query
              AND NOT EXISTS (SELECT 1 FROM strict_results)
        )
        SELECT * FROM strict_results
        UNION ALL
        SELECT * FROM fallback_results
        ORDER BY keyword_score DESC
        LIMIT :limit
    """)

    rows = db.execute(
        stmt, {"query": query, "limit": limit}
    ).mappings().all()

    return [dict(row) for row in rows]
