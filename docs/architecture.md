# Architecture

## Admin Workflow

`create_rag.py --folder ./HR_docs --rag_name HR_RAG --department HR`

1. Parse PDF, DOCX, TXT, CSV, Excel.
2. Chunk with metadata: rag_name, department, file_name, section, timestamp.
3. Generate embeddings through Azure OpenAI.
4. Upsert to Qdrant collection named by admin.
5. Use manifest hashing to detect additions, updates and deletions.

## User Workflow

1. User selects department in React UI.
2. Backend checks registry.
3. Query Qdrant if department has RAG.
4. Query Wiki connector if department has wiki enabled.
5. Fuse and deduplicate results.
6. Send context to Azure OpenAI chat model.
7. Return answer and citations.
