from fastapi import FastAPI
from app.core.config import settings
from app.api.routes import router
from app.database.connection import Base,engine
from app.database import models  # register ORM models
app=FastAPI(title=settings.app_name,description="Distributed agentic document intelligence and RAG platform",version="0.1.0")
app.include_router(router,prefix="/api/v1")
@app.on_event("startup")
def startup(): Base.metadata.create_all(bind=engine)
