from fastapi import APIRouter
from app.core.qdrant_service import QdrantService

router = APIRouter()

@router.get("/departments")
def departments():
    return [{"department": item["department"]} for item in QdrantService().get_departments()]
