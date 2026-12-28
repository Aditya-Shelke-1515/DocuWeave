from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_name: str = "DocuWeave"
    database_url: str = "postgresql://docuweave:docuweave@localhost:5432/docuweave"
    redis_url: str = "redis://localhost:6379/0"
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_topic: str = "docuweave.document.uploaded"
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "docuweave"
    minio_secret_key: str = "docuweave-secret"
    minio_bucket: str = "documents"
    minio_secure: bool = False
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    embedding_model: str = "BAAI/bge-base-en-v1.5"
    reranker_model: str = "BAAI/bge-reranker-base"
    chunk_size: int = 600
    chunk_overlap: int = 100
    retrieval_candidates: int = 20
    retrieval_top_k: int = 6
    enable_kafka: bool = True

@lru_cache
def get_settings(): return Settings()
settings = get_settings()
