from sqlalchemy import text
from sqlalchemy.orm import Session

def keyword_search(db: Session, query: str, limit: int=20) -> list[dict]:
    stmt=text("""SELECT id, document_id, chunk_index, page_number, content, metadata_json,
        ts_rank_cd(to_tsvector('english', content), websearch_to_tsquery('english', :query)) AS keyword_score
        FROM document_chunks WHERE to_tsvector('english', content) @@ websearch_to_tsquery('english', :query)
        ORDER BY keyword_score DESC LIMIT :limit""")
    rows=db.execute(stmt,{"query":query,"limit":limit}).mappings().all()
    return [dict(r) for r in rows]
