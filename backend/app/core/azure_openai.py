from openai import AzureOpenAI
from app.core.config import settings

class AzureOpenAIService:
    def __init__(self):
        self.client = AzureOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
        )

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        response = self.client.embeddings.create(
            model=settings.azure_openai_embedding_deployment,
            input=texts,
        )
        return [item.embedding for item in response.data]

    def answer(self, question: str, contexts: list[dict]) -> str:
        context_text = "\n\n".join(
            f"Source: {c.get('source_label')}\n{c.get('text')}"
            for c in contexts
        )
        messages = [
            {"role": "system", "content": "You are an enterprise assistant. Answer only from supplied context. Do not include inline citation markers or source numbers in the answer. If context is insufficient, say so."},
            {"role": "user", "content": f"Question: {question}\n\nContext:\n{context_text}"},
        ]
        response = self.client.chat.completions.create(
            model=settings.azure_openai_chat_deployment,
            messages=messages,
            temperature=0.1,
        )
        return response.choices[0].message.content or ""
