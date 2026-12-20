from uuid import uuid4
from sqlalchemy.orm import Session
from app.database.models import Document, DocumentChunk
from app.ingestion.extraction import extract_pdf_pages
from app.ingestion.chunking import chunk_pages
from app.ingestion.embeddings import embed_texts

def process_document(db: Session, document: Document, pdf_bytes: bytes) -> int:
    try:
        document.status="processing"; db.commit()
        pages=extract_pdf_pages(pdf_bytes)
        if not pages: raise ValueError("No extractable text found; PDF may be empty or unreadable.")
        chunks=chunk_pages(pages); vectors=embed_texts([x["content"] for x in chunks])
        for item, vector in zip(chunks, vectors):
            db.add(DocumentChunk(id=str(uuid4()), document_id=document.id, chunk_index=item["chunk_index"], page_number=item["page_number"], content=item["content"], metadata_json={"filename":document.filename}, embedding=vector))
        document.status="indexed"; db.commit(); return len(chunks)
    except Exception as exc:
        db.rollback(); document.status="failed"; document.error_message=str(exc)[:2000]; db.commit(); raise
