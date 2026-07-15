import json
import logging

from app.core.azure_openai import AzureOpenAIService
from app.core.qdrant_service import QdrantService
from app.services.wiki_mcp import WikiMCPConnector

logger = logging.getLogger(__name__)

class RetrievalService:
    def __init__(self):
        self.azure = AzureOpenAIService()
        self.qdrant = QdrantService()
        self.wiki = WikiMCPConnector()

    def _summarize_results(self, results: list[dict]) -> list[dict]:
        summary = []
        for item in results:
            summary.append({
                "file_name": item.get("file_name"),
                "score": item.get("score"),
                "source_type": item.get("source_type"),
                "section": item.get("section"),
            })
        return summary

    def _results_for_log(self, results: list[dict]) -> str:
        return json.dumps(self._summarize_results(results), ensure_ascii=False)

    async def retrieve(self, department: str, query: str, top_k: int = 5) -> tuple[list[dict], list[str]]:
        results, routed = [], []
        rag_name = self.qdrant.get_rag_name_for_department(department)

        if rag_name:
            vec = self.azure.embed([query])[0]
            rag_results = self.qdrant.search(rag_name, vec, top_k)
            logger.info(
                "Qdrant retrieval completed | department=%s | query=%s | rag_name=%s | result_count=%s | results=%s",
                department,
                query,
                rag_name,
                len(rag_results),
                self._results_for_log(rag_results),
            )
            results.extend(rag_results)
            routed.append(rag_name)
        else:
            logger.info("No active RAG found for department | department=%s | query=%s", department, query)

        wiki_results = await self.wiki.search("", query, top_k)
        logger.info(
            "Wiki retrieval completed across full wiki | selected_department=%s | query=%s | result_count=%s | results=%s",
            department,
            query,
            len(wiki_results),
            self._results_for_log(wiki_results),
        )
        results.extend(wiki_results)
        routed.append("Wiki")
        return results, routed
