# Enterprise Department-wise Hybrid RAG Platform

A production-oriented **Hybrid Retrieval-Augmented Generation (RAG) platform** for multi-department enterprise knowledge discovery.

This project demonstrates how to build a scalable internal AI assistant where each department maintains its own document knowledge base while users query through a unified chat experience.

It is designed to be strong enough for:

- **portfolio and resume showcase**
- **public GitHub presentation**
- **enterprise RAG reference architecture**
- **local development and cloud deployment experiments**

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

## Resume-Friendly Project Summary

If you are linking this repository from a resume, portfolio, or LinkedIn, this project highlights experience in:

- **Generative AI / LLM application development**
- **RAG pipeline design and document ingestion workflows**
- **Vector databases and semantic retrieval**
- **FastAPI microservice development**
- **React frontend integration for AI products**
- **Cloud-native deployment with Docker and Kubernetes**
- **Production engineering concerns such as caching, observability, and CI/CD**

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

```text
Admin: folder + rag_name -> parse -> chunk -> Azure OpenAI embeddings -> Qdrant collection
User: department + query -> Qdrant RAG + Wiki connector -> fusion/rank -> Azure GPT -> answer + citations
```

For more implementation detail, see [docs/architecture.md](docs/architecture.md).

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

> **Important:** The application will not be fully functional without valid Azure OpenAI configuration. Keep real credentials out of Git and use `.env.example` only as a template.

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

## Suggested Use Cases

- Internal enterprise knowledge assistant
- Department-wise policy and process search
- HR, Finance, IT, Legal, or Operations document Q&A
- Starter template for enterprise GenAI solutions
- Portfolio project demonstrating end-to-end AI product engineering

## Current Capabilities and Limitations

Current state of the repository:

- document ingestion is script-driven
- frontend-based document upload is not implemented yet
- authentication and role-based access control are not implemented yet
- external wiki integration depends on environment configuration
- sample documents are for demonstration and local experimentation

## Notes for Public GitHub Publishing

When publishing this project publicly:

- keep secrets and real credentials out of `.env`
- use `.env.example` as the configuration template
- avoid committing proprietary enterprise documents
- replace any private sample content with safe demo material
- add screenshots, architecture diagrams, or demo GIFs for stronger portfolio impact
- add a license file before broad public reuse

## Future Enhancements

Potential improvements you can mention in interviews or extend later:

- authentication and role-based access control
- document upload UI from the frontend
- streaming responses in chat
- evaluation dashboards for answer quality
- multi-tenant access control and audit logging
- support for additional enterprise knowledge connectors

## Project Status

This repository is currently best suited as a:

- portfolio / resume project
- enterprise RAG reference implementation
- local development and deployment-learning project

## License

No license file is included yet. If you plan to make this repository public, add a license such as MIT, Apache-2.0, or another license that matches how you want others to use the project.
