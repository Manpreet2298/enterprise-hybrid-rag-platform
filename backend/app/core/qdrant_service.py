import logging
import time

from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from app.core.config import settings

logger = logging.getLogger(__name__)
DEPARTMENT_DISCOVERY_RETRIES = 3
DEPARTMENT_DISCOVERY_DELAY_SECONDS = 0.5

class QdrantService:
    def __init__(self):
        self.client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key or None)

    def list_collections(self) -> list[str]:
        return sorted(collection.name for collection in self.client.get_collections().collections)

    def collection_exists(self, name: str) -> bool:
        return name in self.list_collections()

    def get_collection_payload_sample(self, collection: str) -> dict | None:
        records, _ = self.client.scroll(
            collection_name=collection,
            limit=1,
            with_payload=True,
            with_vectors=False,
        )
        if not records:
            return None

        payload = getattr(records[0], "payload", None) or {}
        return payload if isinstance(payload, dict) else None

    def _build_department_rag_mapping(self) -> dict[str, str]:
        mapping: dict[str, str] = {}

        for collection in self.list_collections():
            payload = self.get_collection_payload_sample(collection)
            if not payload:
                continue

            department = str(payload.get("department") or "").strip()
            rag_name = str(payload.get("rag_name") or collection).strip()
            if not department or not rag_name:
                continue

            existing_rag = mapping.get(department)
            if existing_rag and existing_rag != rag_name:
                logger.warning(
                    "Multiple active RAG mappings found for department; keeping first mapping | department=%s | existing_rag=%s | ignored_rag=%s",
                    department,
                    existing_rag,
                    rag_name,
                )
                continue

            mapping[department] = rag_name

        return mapping

    def get_department_rag_mapping(self) -> dict[str, str]:
        last_error: Exception | None = None

        for attempt in range(1, DEPARTMENT_DISCOVERY_RETRIES + 1):
            try:
                mapping = self._build_department_rag_mapping()
                if mapping:
                    return mapping

                logger.warning(
                    "Department discovery returned empty mapping from Qdrant | attempt=%s/%s",
                    attempt,
                    DEPARTMENT_DISCOVERY_RETRIES,
                )
            except Exception as exc:
                last_error = exc
                logger.warning(
                    "Department discovery failed while reading Qdrant | attempt=%s/%s | error=%s",
                    attempt,
                    DEPARTMENT_DISCOVERY_RETRIES,
                    exc,
                )

            if attempt < DEPARTMENT_DISCOVERY_RETRIES:
                time.sleep(DEPARTMENT_DISCOVERY_DELAY_SECONDS)

        if last_error:
            logger.error(
                "Department discovery exhausted retries after Qdrant errors; returning empty mapping | retries=%s | error=%s",
                DEPARTMENT_DISCOVERY_RETRIES,
                last_error,
            )
        else:
            logger.warning(
                "Department discovery exhausted retries with empty results; returning empty mapping | retries=%s",
                DEPARTMENT_DISCOVERY_RETRIES,
            )

        return {}

    def get_departments(self) -> list[dict[str, str]]:
        return [
            {"department": department, "rag_name": rag_name}
            for department, rag_name in sorted(self.get_department_rag_mapping().items())
        ]

    def get_rag_name_for_department(self, department: str) -> str | None:
        return self.get_department_rag_mapping().get((department or "").strip())

    def ensure_collection(self, name: str):
        if not self.collection_exists(name):
            self.client.create_collection(
                collection_name=name,
                vectors_config=VectorParams(size=settings.embedding_dimension, distance=Distance.COSINE),
            )

    def upsert(self, collection: str, points: list[PointStruct]):
        self.ensure_collection(collection)
        if points:
            self.client.upsert(collection_name=collection, points=points)

    def search(self, collection: str, vector: list[float], top_k: int = 5) -> list[dict]:
        self.ensure_collection(collection)
        hits = self.client.search(collection_name=collection, query_vector=vector, limit=top_k, with_payload=True)
        return [{"score": h.score, **(h.payload or {})} for h in hits]

    def delete_by_file(self, collection: str, file_name: str):
        if not self.collection_exists(collection):
            return
        flt = Filter(must=[FieldCondition(key="file_name", match=MatchValue(value=file_name))])
        self.client.delete(collection_name=collection, points_selector=flt)
