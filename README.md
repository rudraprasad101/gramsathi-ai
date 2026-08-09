<p align="center">
  <img src="gramsathi_frontend/images/logo.png" alt="GramSathi AI Logo" width="500"/>
</p>

<h1 align="center">GramSathi AI — ଗ୍ରାମସାଥୀ AI</h1>
<h3 align="center">Digital Governance & Rural Service Tracking System</h3>

<p align="center">
  <img src="https://img.shields.io/badge/Django-6.0-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django"/>
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/>
  <img src="https://img.shields.io/badge/Ollama-Local%20LLM-black?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama"/>
  <img src="https://img.shields.io/badge/pgvector-PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="pgvector"/>
  <img src="https://img.shields.io/badge/Languages-English%20%7C%20Odia%20%7C%20Sambalpuri-FF6B00?style=for-the-badge" alt="Languages"/>
</p>

<p align="center">
  A production-grade, Dockerized full-stack system where <strong>Sathis</strong> (volunteers) submit applications for villagers, <strong>Admins</strong> review and update status, and <strong>Villagers</strong> track their applications — with multilingual UI (English, Odia, Sambalpuri), transparent audit trails, and an <strong>Integrated AI Chatbot (Local RAG System)</strong> for querying government schemes.
</p>

---

## 🏗️ Architecture

```text
Frontend (HTML/JS)  ↔  REST API (Django/Gunicorn)  ↔  Celery/Redis (Async Workers)
                                 ↕                              
                     Ollama (Local LLM + Embeddings) ↔  PostgreSQL (pgvector)
```

### Tech Stack
| Layer | Technology |
|-------|-----------|
| Backend | Django 6.0, Django REST Framework, Gunicorn |
| Async Workers | Celery, Redis |
| AI / RAG | LangChain, Ollama, pgvector |
| Database | PostgreSQL (Production) / SQLite (Local Dev fallback) |
| Frontend | Vanilla HTML, CSS, JavaScript, GSAP Animations, marked.js |
| Deployment | Docker, Docker Compose |

---

## 🚀 Quick Setup

GramSathi supports two ways to run: **Full Stack (Docker)** or **Local Dev (Python)**.

### Option 1: Full Stack with Docker (Recommended)
This runs the complete production-like environment including PostgreSQL, Redis, Celery workers, and the local Ollama AI models.

**Prerequisites:**
- Docker Desktop
- Ollama installed locally (for the AI features)
- Pull the required models: `ollama pull qwen2.5:1.5b` (or `ministral-3:14b-cloud`) and `ollama pull qwen3-embedding:0.6b`

**Command:**
```powershell
# Starts Ollama serve and docker compose in separate windows
.\start.ps1
```

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000/api/

### Option 2: Local Dev (No Docker, No Celery)
This runs a lightweight version using SQLite and an in-memory cache, skipping Docker entirely.

**Command:**
```powershell
# Runs migrations, creates admin, and starts Django dev server
.\run_local.ps1
```

- **Django Admin:** http://localhost:8000/admin/ (Credentials: `admin` / `admin123`)

---

## 🤖 AI / RAG System (GramSathi AI)

GramSathi features a privacy-first, fully local AI chatbot that answers questions about government schemes based purely on the database records.

- **LLM:** Uses Ollama locally. Configured for `ministral-3:14b-cloud` (or fallback to `qwen2.5:1.5b` / `llama3`).
- **Embeddings:** Uses `qwen3-embedding:0.6b`.
- **Vector Store:** Uses PostgreSQL with the `pgvector` extension.
- **Resilience:** Gunicorn is configured with a 300s timeout to allow for local LLM inference without dropping connections.

---

## 📁 Project Structure

```text
GramSathi/
├── docker-compose.yml      # Orchestrates Postgres, Redis, Django, Celery, Nginx
├── start.ps1               # Bootstraps Docker & Ollama environments
├── run_local.ps1           # Bootstraps local non-Docker environment
├── gramsathi_backend/
│   ├── Dockerfile          # Python backend image (runs gunicorn)
│   ├── requirements.txt
│   ├── gramsathi/          # Settings (CORS, JWT, Redis/Celery config)
│   ├── schemes/            # Schemes app + rag_service.py (LangChain logic)
│   ├── applications/       # Core app logic
│   ├── notifications/      # Celery-powered notifications
│   └── ...
└── gramsathi_frontend/
    ├── Dockerfile          # Nginx frontend image
    ├── index.html          # Chat AI & Role selection
    ├── apply.html          # Scheme application wizard
    └── ...
```

---

## 🔌 API Reference

### Public Endpoints (No Auth)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/apply/` | Submit new application |
| GET | `/api/status/<tracking_id>/` | Track by tracking ID |
| GET | `/api/status/phone/<phone>/` | Track by phone number |
| GET | `/api/schemes/` | List active schemes |
| POST | `/api/schemes/ask/` | Chat with the GramSathi AI |
| GET | `/api/notifications/<phone>/` | View notifications |

### Admin Endpoints (JWT Required)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login/` | Get JWT token |
| GET | `/api/admin/applications/` | List all (paginated, filterable) |
| PUT | `/api/admin/update-status/<id>/` | Update status (triggers Celery) |
| GET | `/api/admin/audit-logs/` | View immutable audit trail |

---

## 🎨 "Atmospheric Ink" Design System

GramSathi features a bespoke, premium design system tailored for government services:
- **Cinematic Entrance**: A 3D-space reveal sequence where the logo emerges with depth and floating dynamics before docking into the navigation.
- **Magnetic Interactions**: 3D tilt and shadow scaling on key UI elements (logo, cards) powered by GSAP.
- **Deep Ink Aesthetic**: High-contrast, glassmorphic interfaces using **OKLCH color tokens** for vibrant yet professional visual hierarchy.
- **Responsive Fluid Typography**: Optimized for high-density displays with specific "Optimal Boldness" weights for Odia and Sambalpuri scripts.

---

## 🛠️ Advanced Admin Tools

- **Multilingual Rejection Engine**: Automates the generation of official rejection explanations in English, Odia, and Sambalpuri based on eligibility data (income, land, age).
- **Eligibility Analysis Card**: Real-time pre-decision analysis visualization in the admin modal to assist in application reviews.
- **Scroll-Aware UI**: Dynamic scroll indicators and sticky headers to manage dense administrative application queues.

---

## 🌍 Language & Localization

GramSathi is built with a "Regional First" mindset:
- **Dynamic Switching**: Flicker-free, real-time language switching for all static and dynamic content.
- **Centralized Source**: Single-source-of-truth translation system via `translations.json`.
- **Indic Script Optimization**: Enhanced font-weighting and contrast specifically tuned for the Noto Sans Odia font family to meet government readability standards.

---

## 📝 Key Design Decisions

- **Full Dockerization:** Zero-config setup with `docker-compose`. Nginx serves frontend, Gunicorn serves backend.
- **Backend Robustness:** Implemented Redis caching, strict rate-limiting for RAG queries, Tenacity retries, and structured Docker logging.
- **Asynchronous Tasks:** Application updates trigger background Celery workers for notification delivery.
- **RAG Architecture:** Fully local vector search using `pgvector` and Ollama, ensuring data privacy for government schemes.
- **Atmospheric UI/UX**: Moving beyond "generic AI aesthetics" to a distinctive, brand-first cinematic experience.
