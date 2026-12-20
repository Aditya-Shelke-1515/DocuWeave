# DocuWeave

**Distributed Agentic Document Intelligence Platform**

DocuWeave is a backend-first RAG platform for asking evidence-grounded questions over PDF collections. It combines asynchronous ingestion, hybrid retrieval, reranking and a LangGraph answer workflow.

## Architecture

### Ingestion
1. FastAPI accepts a PDF and stores the original in MinIO.
2. FastAPI publishes `document.uploaded` to Kafka.
3. A Kafka worker downloads the PDF.
4. PyMuPDF extracts digital text; Tesseract OCR handles pages with little/no extractable text.
5. Structure-aware recursive chunking creates page-aware chunks.
6. `BAAI/bge-base-en-v1.5` generates 768-dimensional vectors.
7. PostgreSQL + pgvector stores chunks, metadata and vectors; HNSW accelerates cosine-distance search.

### Query
1. FastAPI receives a question and BGE embeds it.
2. Dense vector search and PostgreSQL Full-Text Search retrieve candidates.
3. Reciprocal Rank Fusion combines rankings.
4. `BAAI/bge-reranker-base` reranks candidates.
5. LangGraph coordinates retrieval, Gemini answer generation and evidence checking.
6. The API returns the answer with document/page source references.

## Stack
Python, FastAPI, PyMuPDF, Tesseract, BGE embeddings, PostgreSQL, pgvector, HNSW, PostgreSQL FTS, RRF, BGE reranker, Kafka, LangGraph, Gemini API, Redis, MinIO, Docker Compose and Pytest.

## Quick start
1. `cp .env.example .env`
2. Set `GEMINI_API_KEY` in `.env`.
3. Run `docker compose up --build`.
4. Open Swagger at http://localhost:8000/docs.

First startup can take time while the BGE embedding and reranker models download.

## API examples
Upload: `curl -X POST http://localhost:8000/api/v1/documents -F 'file=@sample.pdf'`

Check status: `curl http://localhost:8000/api/v1/documents/YOUR_DOCUMENT_ID`

Ask: `curl -X POST http://localhost:8000/api/v1/query -H 'Content-Type: application/json' -d '{"question":"Summarize this document"}'`

## Engineering notes and limitations
- Chunk size 600 and overlap 100 are initial targets. Current chunking approximates tokens as about four English characters per token to avoid an additional tokenizer dependency; replace with tokenizer-aware sizing and benchmark before production.
- OCR fallback is page-level and based on extracted text length; mixed pages containing both selectable text and important images may need additional image/table extraction.
- The configured Gemini model name is a default; verify availability for your API key and change `GEMINI_MODEL` if needed.
- Redis client setup is included, but cache reads/writes and invalidation are not yet wired into the query path.
- The cosine distance threshold is not hard-enforced; tune one against held-out evaluation data instead of assuming a universal threshold.
- This is an engineering baseline, not production-hardened multi-tenant software. Add authentication/authorization, upload limits, malware scanning, robust retries and dead-letter topics, idempotency, migrations, observability, secure secrets, rate limiting and stronger citation-grounding tests before production.

## Tests
Run `pytest -q`.

## GitHub publishing checklist
- Never commit `.env` or real API keys.
- Add a representative, non-sensitive PDF under a `samples/` folder only if you have permission to share it.
- Add screenshots of Swagger and successful upload/query runs after testing locally.
- Confirm the Gemini model identifier enabled for your Google AI account; override `GEMINI_MODEL` if the configured default is not available to your account.

## Evaluation helpers
`evaluation/metrics.py` provides Precision@K and Recall@K functions. Add a labelled JSONL dataset under `evaluation/dataset/` and build a runner around your chosen benchmark questions. Faithfulness and answer relevance should be assessed with a documented human rubric or a carefully validated evaluator; do not report scores until you have run the evaluation.
