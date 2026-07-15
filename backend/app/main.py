from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from app.api.chat import router as chat_router
from app.api.rag import router as rag_router
from app.core.config import settings
from app.core.logging import configure_logging

configure_logging()
app = FastAPI(title="Enterprise Hybrid RAG", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/api", tags=["chat"])
app.include_router(rag_router, prefix="/api", tags=["rag"])
Instrumentator().instrument(app).expose(app)

@app.get("/health")
def health():
    return {"status": "ok", "env": settings.app_env}
