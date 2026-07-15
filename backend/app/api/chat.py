import hashlib
from fastapi import APIRouter
from app.models.chat import ChatRequest, ChatResponse, Citation
from app.services.retrieval import RetrievalService
from app.services.fusion import FusionService
from app.core.azure_openai import AzureOpenAIService
from app.core.redis_cache import RedisCache

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    cache = RedisCache()
    key = "chat:" + hashlib.sha256(f"{request.department}:{request.query}:{request.top_k}".encode()).hexdigest()
    if request.use_cache:
        cached = cache.get_json(key)
        if cached:
            return cached

    retrieval = RetrievalService()
    raw, routed = await retrieval.retrieve(request.department, request.query, request.top_k)
    fused = FusionService().fuse(raw, limit=max(request.top_k, 5))
    answer = AzureOpenAIService().answer(request.query, fused)
    response = ChatResponse(
        answer=answer,
        routed_to=routed,
        citations=[Citation(**{k: item.get(k) for k in ["source_type", "source_label", "file_name", "section", "score"]}) for item in fused],
    ).model_dump()
    cache.set_json(key, response, 300)
    return response
