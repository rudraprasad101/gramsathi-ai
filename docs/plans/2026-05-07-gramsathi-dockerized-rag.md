# GramSathi Dockerized RAG Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Transform GramSathi into a fully Dockerized, free-infrastructure platform with an Ollama-powered RAG system for intelligent government scheme queries, followed by asynchronous backend enhancements and frontend UI integration.

**Architecture:** A unified `docker-compose.yml` orchestrating PostgreSQL (with `pgvector`), Redis, Ollama, a Django/Celery backend, and an Nginx-served frontend. The RAG system uses local Ollama models (e.g., Llama 3/Mistral and an embedding model) for zero-cost, private AI inference. LangChain facilitates the retrieval from `pgvector`.

**Tech Stack:** Docker Compose, Ollama (Llama3/Mistral, Nomic-Embed-Text), Django 6.0, Django REST Framework, Celery, PostgreSQL + pgvector, Redis, LangChain, Vanilla JS/HTML.

---

### Task 1: Initialize Docker Infrastructure & Data Stores

**Files:**
- Create: `docker-compose.yml`
- Create: `gramsathi_backend/Dockerfile`
- Create: `gramsathi_frontend/Dockerfile`

**Step 1: Define the core docker-compose services**
Create the `docker-compose.yml` defining:
1. `db`: PostGIS/pgvector image (`pgvector/pgvector:pg15`).
2. `redis`: Redis alpine for Celery brokering.
3. `ollama`: Official Ollama image with GPU bindings if applicable.
4. `backend`: Django API.
5. `celery`: Celery worker for async signals.
6. `frontend`: Nginx serving the static frontend.

**Step 2: Create backend and frontend Dockerfiles**
- `gramsathi_backend/Dockerfile`: Python 3.10+, installs `requirements.txt`, runs gunicorn.
- `gramsathi_frontend/Dockerfile`: Nginx alpine, copying files to `/usr/share/nginx/html`.

**Step 3: Update `.env.example`**
Add DB and Redis connection strings, and `OLLAMA_BASE_URL=http://ollama:11434`.

---

### Task 2: Configure Ollama Models

**Files:**
- Create: `scripts/init-ollama.sh`

**Step 1: Create an initialization script**
Write a shell script to automatically pull the necessary free models into the Ollama container once it starts.
- Chat model: `ollama run llama3` (or `mistral`)
- Embedding model: `ollama run nomic-embed-text`

**Step 2: Add to docker-compose**
Attach a one-off `ollama-init` service in `docker-compose.yml` that waits for Ollama to be ready and runs the script.

---

### Task 3: Backend RAG Integration (pgvector & LangChain)

**Files:**
- Modify: `gramsathi_backend/requirements.txt`
- Create: `gramsathi_backend/schemes/rag_service.py`
- Modify: `gramsathi_backend/gramsathi/settings.py`

**Step 1: Install Dependencies**
Add `langchain`, `langchain-community`, `psycopg2-binary`, `pgvector`, and `celery` to `requirements.txt`.

**Step 2: Configure pgvector and DB in settings**
Ensure Django uses PostgreSQL and setup Celery broker/backend to point to `redis://redis:6379/0`.

**Step 3: Build the RAG Service**
In `rag_service.py`, implement LangChain logic connecting to Ollama:
```python
from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores.pgvector import PGVector

# Configure Ollama embeddings and Chat model pointing to http://ollama:11434
# Implement semantic search over 'Scheme' documents.
```

---

### Task 4: Ingest Schemes into Vector Store

**Files:**
- Create: `gramsathi_backend/schemes/management/commands/ingest_schemes.py`

**Step 1: Write ingestion script**
Create a Django management command that reads all existing `Scheme` records from the database, converts their text/details into chunks using LangChain's `RecursiveCharacterTextSplitter`, and embeds them into `pgvector` via `OllamaEmbeddings`.

**Step 2: Execute Ingestion**
Ensure this command can be run as part of the backend initialization or via `docker compose exec`.

---

### Task 5: Expose the RAG API Endpoint

**Files:**
- Modify: `gramsathi_backend/schemes/views.py`
- Modify: `gramsathi_backend/schemes/urls.py`

**Step 1: Create the API View**
Add `ask_scheme_bot(request)` endpoint:
- Extracts user `query`.
- Calls `rag_service.py` to retrieve relevant chunks and generate a response using Ollama.
- Returns JSON standard response using `utils.success_response`.

**Step 2: Route the endpoint**
Map `POST /api/schemes/ask/` to the new view.

---

### Task 6: Decouple Audit & Notifications (Celery)

**Files:**
- Create: `gramsathi_backend/gramsathi/celery.py`
- Modify: `gramsathi_backend/gramsathi/__init__.py`
- Create: `gramsathi_backend/applications/tasks.py`
- Modify: `gramsathi_backend/applications/signals.py`

**Step 1: Initialize Celery App**
Setup `celery.py` for the Django project.

**Step 2: Move logic to async tasks**
In `tasks.py`, define `@shared_task` for `async_create_audit_log` and `async_send_notification`.

**Step 3: Update Signals**
Modify `applications/signals.py` to call `.delay()` on the tasks instead of executing synchronously, ensuring zero blocking on form submissions.

---

### Task 7: Frontend RAG UI Integration

**Files:**
- Modify: `gramsathi_frontend/index.html` (or create `chat.html`)
- Modify: `gramsathi_frontend/js/api.js`
- Modify: `gramsathi_frontend/js/app.js`

**Step 1: Update `api.js`**
Add `askSchemeBot(query)` function to hit the new `/api/schemes/ask/` endpoint.

**Step 2: Add Chat UI**
Add a floating chat widget or a dedicated "Ask Sathi AI" section in the frontend.

**Step 3: Implement Chat Logic in `app.js`**
Wire the UI to take user text (or voice input), show a loading spinner, call `askSchemeBot`, and render the AI response contextually.
