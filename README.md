# Enterprise Department-wise Hybrid RAG Platform

A production-oriented **Hybrid Retrieval-Augmented Generation (RAG) platform** for multi-department enterprise knowledge discovery.

This project demonstrates how to build a scalable internal AI assistant where each department maintains its own document knowledge base while users query through a unified chat experience.

## Why this project stands out

This platform combines practical LLM application engineering with production-minded system design:

- Department-specific RAG collections for isolated knowledge domains
- Incremental ingestion with file hashing and deletion awareness
- Azure OpenAI embeddings and answer generation
- Qdrant vector database for semantic search
- Hybrid retrieval using internal RAG + external wiki-style connector
- Result fusion, deduplication, reranking, and citation-backed answers
- FastAPI backend and React/Vite frontend
- Redis-backed caching support
- Docker Compose local setup
- Kubernetes manifests for AKS-style deployment experiments
- Starter GitHub Actions CI/CD workflow
- Sample monitoring assets for Prometheus and Grafana


## Core Workflow

### Admin flow

1. Upload or prepare department documents
2. Create a department-specific RAG collection
3. Parse, chunk, embed, and store documents in Qdrant
4. Keep the collection updated through incremental ingestion

### User flow

1. Select a department context
2. Ask a natural language question
3. Retrieve results from both department RAG and external wiki-style sources
4. Fuse and rerank results
5. Generate an answer with supporting citations

## Architecture Overview

<img width="1536" height="1024" alt="CustomRAGArchitecture" src="https://github.com/user-attachments/assets/f3ad64aa-96f3-4462-ac8c-8a091a8b204a" />

## Tech Stack

### Backend
- FastAPI
- Azure OpenAI
- Qdrant
- Redis
- Python ingestion scripts

### Frontend
- React
- Vite

### DevOps / Infra
- Docker Compose
- Kubernetes manifests
- GitHub Actions workflow
- Prometheus + Grafana sample configuration

### Architecture




### Demo Video


https://github.com/user-attachments/assets/90e6bc29-f713-4095-af47-1766eb23d231



## Repository Structure

```text
backend/     FastAPI API, ingestion, retrieval, Azure OpenAI, Qdrant, Redis
frontend/    React/Vite chatbot UI
k8s/         Kubernetes Deployment, Service, Ingress, HPA, ConfigMap, Secret templates
docs/        Supporting architecture and project documentation
.github/     GitHub Actions workflow
monitoring/  Prometheus and Grafana sample configs
```

## Prerequisites

Before running the project, make sure you have:

- **Docker** and **Docker Compose** for the easiest local setup
- **Azure OpenAI** access and valid deployment names
- **Python 3.10+** if you want to run ingestion scripts from the host machine
- **Node.js 18+** and **npm** if you want to run the frontend outside Docker

## Environment Configuration

Create a local environment file from the template:

### macOS / Linux

```bash
cp .env.example .env
```

### Windows PowerShell

```powershell
Copy-Item .env.example .env
```

Then edit `.env` with your own values.

Key settings include:

- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`
- `AZURE_OPENAI_CHAT_DEPLOYMENT`
- `QDRANT_URL`
- `REDIS_URL`
- `WIKI_BASE_URL`
- `WIKI_API_TOKEN`

## Quick Start with Docker Compose

Start the full application stack locally:

```bash
docker compose up --build
```

### Access the services

- Frontend: http://localhost:5173
- Backend health check: http://localhost:8000/health
- Qdrant: http://localhost:6333

## Create a Department RAG Collection

### Option A: Run from the host machine

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

#### macOS / Linux

```bash
source .venv/bin/activate
```

#### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies and create a collection:

```bash
pip install -r requirements.txt
python scripts/create_rag.py --folder ./sample_docs/HR_docs --rag_name HR_RAG --department HR
```

### Option B: Run inside Docker

```bash
docker compose exec backend python scripts/create_rag.py --folder /app/sample_docs/HR_docs --rag_name HR_RAG --department HR
```

## Example Chat API Request

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"department":"HR","query":"What is the leave policy?","top_k":5}'
```
