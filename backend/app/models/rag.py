from pydantic import BaseModel

class RagInfo(BaseModel):
    department: str
    rag_name: str | None = None
