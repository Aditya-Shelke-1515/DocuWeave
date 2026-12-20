from sqlalchemy import text
from sqlalchemy.orm import Session

def vector_search(db: Session, vector: list[float], limit: int=20) -> list[dict]:
    stmt=text("""SELECT id, document_id, chunk_index, page_number, content, metadata_json,
        embedding <=> CAST(:embedding AS vector) AS distance
        FROM document_chunks ORDER BY embedding <=> CAST(:embedding AS vector) LIMIT :limit""")
    rows=db.execute(stmt,{"embedding":str(vector),"limit":limit}).mappings().all()
    return [dict(r) for r in rows]
