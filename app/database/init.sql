CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS documents (id VARCHAR(36) PRIMARY KEY, filename VARCHAR(512) NOT NULL, object_key VARCHAR(1024) NOT NULL UNIQUE, status VARCHAR(32) NOT NULL DEFAULT 'uploaded', error_message TEXT, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
CREATE TABLE IF NOT EXISTS document_chunks (id VARCHAR(36) PRIMARY KEY, document_id VARCHAR(36) NOT NULL REFERENCES documents(id) ON DELETE CASCADE, chunk_index INTEGER NOT NULL, page_number INTEGER, content TEXT NOT NULL, metadata_json JSONB NOT NULL DEFAULT '{}'::jsonb, embedding VECTOR(768) NOT NULL);
CREATE INDEX IF NOT EXISTS ix_chunks_embedding_hnsw ON document_chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS ix_chunks_content_fts ON document_chunks USING gin (to_tsvector('english', content));
