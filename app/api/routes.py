from uuid import uuid4
import io
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from minio import Minio
from app.core.config import settings
from app.database.connection import get_db
from app.database.models import Document
from app.messaging.producer import publish_document_uploaded
router=APIRouter()
def object_store():
    client=Minio(settings.minio_endpoint,access_key=settings.minio_access_key,secret_key=settings.minio_secret_key,secure=settings.minio_secure)
    if not client.bucket_exists(settings.minio_bucket): client.make_bucket(settings.minio_bucket)
    return client
@router.post("/documents",status_code=202)
async def upload_document(file: UploadFile=File(...),db: Session=Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".pdf"): raise HTTPException(400,"Only PDF files are supported.")
    content=await file.read()
    if not content.startswith(b"%PDF"): raise HTTPException(400,"Uploaded file is not a valid PDF.")
    doc_id=str(uuid4()); key=f"{doc_id}/{file.filename}"
    try: object_store().put_object(settings.minio_bucket,key,io.BytesIO(content),len(content),content_type="application/pdf")
    except Exception as exc: raise HTTPException(503,f"Object storage unavailable: {exc}")
    doc=Document(id=doc_id,filename=file.filename,object_key=key,status="uploaded"); db.add(doc); db.commit()
    if settings.enable_kafka:
        try: publish_document_uploaded(doc_id)
        except Exception as exc:
            doc.status="queue_failed"; doc.error_message=str(exc)[:2000]; db.commit()
            raise HTTPException(503,"Document stored, but Kafka event publishing failed.")
    else:
        from app.ingestion.pipeline import process_document
        process_document(db,doc,content)
    return {"document_id":doc_id,"filename":file.filename,"status":doc.status}
@router.get("/documents/{document_id}")
def document_status(document_id: str,db: Session=Depends(get_db)):
    doc=db.get(Document,document_id)
    if not doc: raise HTTPException(404,"Document not found.")
    return {"document_id":doc.id,"filename":doc.filename,"status":doc.status,"error_message":doc.error_message,"created_at":doc.created_at}
class QueryRequest(BaseModel): question: str=Field(min_length=3,max_length=4000)
@router.post("/query")
def ask(payload: QueryRequest, db: Session = Depends(get_db)):
    try:
        import re
        from app.agents.graph import build_graph

        result = build_graph(db).invoke({"question": payload.question})

        answer = result.get("verified_answer", result.get("draft", ""))

        citations = set(
            re.findall(
                r"\[Document ([0-9a-f-]+), page (\d+)\]",
                answer,
                re.IGNORECASE
            )
        )

        sources = [
            {
                "document_id": x["document_id"],
                "page_number": x.get("page_number"),
                "chunk_id": x["id"],
                "reranker_score": x.get("reranker_score")
            }
            for x in result.get("context", [])
            if (
                x["document_id"],
                str(x.get("page_number"))
            ) in citations
        ]

        return {
            "answer": answer,
            "sources": sources
        }

    except Exception as exc:
        raise HTTPException(500, f"Question answering failed: {exc}")
@router.get("/health")
def health(): return {"status":"ok","service":settings.app_name}
