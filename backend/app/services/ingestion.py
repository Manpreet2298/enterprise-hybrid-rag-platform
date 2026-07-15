from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid5, NAMESPACE_URL
from qdrant_client.http.models import PointStruct
from app.services.document_parser import DocumentParser, SUPPORTED
from app.services.chunker import TextChunker
from app.services.manifest import ManifestStore
from app.core.azure_openai import AzureOpenAIService
from app.core.qdrant_service import QdrantService

class IngestionService:
    def __init__(self):
        self.parser = DocumentParser()
        self.chunker = TextChunker()
        self.azure = AzureOpenAIService()
        self.qdrant = QdrantService()

    def ingest_folder(self, folder: str, rag_name: str, department: str | None = None) -> dict:
        base = Path(folder).resolve()
        files = [p for p in base.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED and not p.name.startswith(".")]
        manifest = ManifestStore(base, rag_name)
        changed, deleted = manifest.changed_files(files)

        for file_name in deleted:
            self.qdrant.delete_by_file(rag_name, file_name)

        total_chunks = 0
        for path in changed:
            self.qdrant.delete_by_file(rag_name, path.name)
            docs = self.parser.parse(path)
            payloads = []
            for doc in docs:
                for idx, chunk in enumerate(self.chunker.chunk(doc["text"])):
                    payloads.append({
                        "text": chunk,
                        "rag_name": rag_name,
                        "department": department,
                        "file_name": path.name,
                        "section": doc["section"],
                        "chunk_index": idx,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "source_type": "RAG",
                        "source_label": f"📄 RAG ({rag_name}, {path.name}, {doc['section']})",
                    })
            embeddings = self.azure.embed([p["text"] for p in payloads])
            points = [PointStruct(id=str(uuid5(NAMESPACE_URL, f"{rag_name}:{p['file_name']}:{p['section']}:{p['chunk_index']}")), vector=e, payload=p) for p, e in zip(payloads, embeddings)]
            self.qdrant.upsert(rag_name, points)
            total_chunks += len(points)

        manifest.save_version(rag_name, department or "")
        return {"rag_name": rag_name, "changed_files": len(changed), "deleted_files": len(deleted), "chunks_indexed": total_chunks}
