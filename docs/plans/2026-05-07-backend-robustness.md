# Backend Robustness Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Enhance the GramSathi backend for production readiness by implementing caching, strict rate-limiting, transaction integrity, robust LLM error handling, and structured observability.

**Architecture:** We will leverage our existing Redis container to provide fast in-memory caching and request throttling. We will enforce Django atomic requests to prevent partial data writes, integrate `tenacity` for RAG pipeline resilience, and configure structured JSON logging for Docker compatibility.

**Tech Stack:** Django, Redis, Django REST Framework, Tenacity (for retries), Python Logging.

---

### Task 1: Redis Caching Layer

**Files:**
- Modify: `gramsathi_backend/gramsathi/settings.py`
- Modify: `gramsathi_backend/schemes/views.py`

**Step 1: Configure Redis Cache Backend**
In `settings.py`, add the `CACHES` setting to point to the `REDIS_URL` using `django.core.cache.backends.redis.RedisCache`.

**Step 2: Cache Public Endpoints**
In `schemes/views.py`, use Django's `@cache_page` decorator to cache the `list_schemes` endpoint for 1 hour, since government schemes rarely change. 

---

### Task 3: API Rate Limiting (Throttling)

**Files:**
- Modify: `gramsathi_backend/gramsathi/settings.py`
- Modify: `gramsathi_backend/schemes/views.py`

**Step 1: Configure DRF Throttling**
In `settings.py`, expand the `DEFAULT_THROTTLE_RATES` to include a strict `rag_api` rate limit (e.g., `5/minute`) to prevent overloading the local Ollama instance.

**Step 2: Apply ScopedRateThrottle**
In `schemes/views.py`, add a `ScopedRateThrottle` to the `ask_scheme_bot` view using the `rag_api` scope.

---

### Task 3: Database Transaction Integrity

**Files:**
- Modify: `gramsathi_backend/gramsathi/settings.py`

**Step 1: Enable ATOMIC_REQUESTS**
In `settings.py`, update the `DATABASES['default']` configuration to include `'ATOMIC_REQUESTS': True`. This ensures that if a Django view crashes halfway through saving related models (like an Application and its initial AuditLog before Celery), the entire transaction rolls back cleanly.

---

### Task 4: RAG Pipeline Resilience (Retries & Fallbacks)

**Files:**
- Modify: `gramsathi_backend/requirements.txt`
- Modify: `gramsathi_backend/schemes/rag_service.py`

**Step 1: Install Tenacity**
Add `tenacity>=8.2.0` to `requirements.txt`.

**Step 2: Add Retry Logic to RAG Service**
In `rag_service.py`, decorate the `query_schemes` function with `@retry` from `tenacity`, configuring it with exponential backoff (`wait_exponential`) and a max limit of 3 attempts. This handles temporary Ollama unavailability or timeouts.

---

### Task 5: Structured Logging

**Files:**
- Modify: `gramsathi_backend/gramsathi/settings.py`

**Step 1: Configure Django Logging**
In `settings.py`, configure the `LOGGING` dictionary to output logs to standard output (console) with a detailed formatter (timestamp, module, log level, message). Ensure `django.request` and our custom apps (`applications`, `schemes`) are routed to this console handler. This is critical for Docker-based observability, where `docker logs` will capture the stream.
