from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    department: str = Field(..., examples=["HR", "Finance", "IT", "Wiki"])
    query: str
    top_k: int = 5
    use_cache: bool = True

class Citation(BaseModel):
    source_type: str
    source_label: str
    file_name: str | None = None
    section: str | None = None
    score: float | None = None

class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation] # being referred from qdrant search result , LLM not giving them
    routed_to: list[str] # RAG or WIKI
