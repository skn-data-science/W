# RAG Chat API

FastAPI backend providing Retrieval-Augmented Generation (RAG) chat over a local knowledge base built from PDF and `.prg` source files. It embeds document chunks with a SentenceTransformer model, retrieves the most relevant chunks via FAISS, constructs a prompt, and queries Google's Gemini model for responses. Conversations are persisted in SQLite.

## Features
- API-only (no web UI) FastAPI service with automatic Swagger docs (`/docs`).
- RAG pipeline: PDF + `.prg` ingestion -> chunk JSONL -> embeddings (cached) -> FAISS similarity search.
- Configurable embedding model via `EMBEDDING_MODEL` (default `Qwen/Qwen3-Embedding-0.6B`).
- Gemini answer generation (`gemini-3.1-flash-lite-preview`) — API key passed per request.
- Prompt + context + system/base chunks persisted per conversation (SQLite).
- Dockerfile + docker-compose for containerized deployment.

## Repository Layout
```
api.py                    # FastAPI app
config.py                 # Path + schema config
embeddings/               # Loading & initialization
rag/                      # Retrieval + prompt utils
gemini/                   # Gemini client wrapper
database/                 # DB engine + Conversation model
Data artifacts (mounted in ./data):
  data/output_chunks.jsonl       # Content chunks
  data/rag_prompt_config.jsonl   # System & base prompt config
  data/faiss_index.index         # FAISS index (generated)
  data/chunk_embeddings.npy      # Embeddings (generated)
  data/conversations.db          # SQLite conversation history
  data/pdfs/                     # Source PDFs
  data/prg/                      # Source .prg files
```

## Prerequisites
- Python 3.10+
- A valid Gemini API key (passed in each `/chat` request body)
- (Optional) Docker & Docker Compose

## Quick Start (Local, Windows PowerShell)
```powershell
# 1. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 2. Place your PDFs in .\data\pdfs and .prg files in .\data\prg

# 3. (Optional) Regenerate chunks (writes output_chunks.jsonl)
python generate_rag_data.py

# 4. Start API (Swagger at http://127.0.0.1:8000/docs)
python api.py
```

### Quick Start (Linux/macOS)
```bash
pip install -r requirements.txt
python generate_rag_data.py
python api.py
```

## Docker Deployment
Build + run with compose (preferred; mounts `./data` for persistence):
```powershell
docker compose up --build
```
Then visit: http://localhost:8000/docs

## Conversation Storage
SQLite file: `data/conversations.db` (table `conversations`). Each row includes query, response, derived context, system/base chunks, full assembled prompt, and timestamp.

## Docker Usage Notes
The `docker-compose.yml` mounts `./data` to persist:
- Chunk artifacts (embeddings, FAISS index)
- Conversation history

Build & run:
```powershell
docker compose up --build
```
Then access:
- Swagger: http://localhost:8000/docs

To force re-embedding after content changes:
1. Modify PDFs / `.prg` files
2. Delete `data/chunk_embeddings.npy` and `data/faiss_index.index`
3. Restart the service (embeddings & index rebuild automatically)

