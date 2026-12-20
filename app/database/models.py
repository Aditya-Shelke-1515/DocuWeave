from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector
from app.database.connection import Base
class Document(Base):
    __tablename__="documents"
    id: Mapped[str]=mapped_column(String(36), primary_key=True)
    filename: Mapped[str]=mapped_column(String(512), nullable=False)
    object_key: Mapped[str]=mapped_column(String(1024), nullable=False, unique=True)
    status: Mapped[str]=mapped_column(String(32), default="uploaded", nullable=False)
    error_message: Mapped[str|None]=mapped_column(Text, nullable=True)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    chunks: Mapped[list["DocumentChunk"]]=relationship(back_populates="document", cascade="all, delete-orphan")
class DocumentChunk(Base):
    __tablename__="document_chunks"
    id: Mapped[str]=mapped_column(String(36), primary_key=True)
    document_id: Mapped[str]=mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    chunk_index: Mapped[int]=mapped_column(Integer, nullable=False)
    page_number: Mapped[int|None]=mapped_column(Integer, nullable=True)
    content: Mapped[str]=mapped_column(Text, nullable=False)
    metadata_json: Mapped[dict]=mapped_column(JSON, default=dict)
    embedding: Mapped[list[float]]=mapped_column(Vector(768), nullable=False)
    document: Mapped[Document]=relationship(back_populates="chunks")
Index("ix_document_chunks_embedding_hnsw", DocumentChunk.embedding, postgresql_using="hnsw", postgresql_ops={"embedding":"vector_cosine_ops"})
