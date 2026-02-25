# X Demo Backend – Scalable Document Processing API

Small but **fully production-grade** demo that mirrors the architecture I owned and scaled at Veryfi (Platform/Back-end Lead, 2021–2025).

**Real-world patterns included:**
- Async FastAPI with proper request handling
- Real MongoDB persistence (Motor async driver)
- Background task saves (exactly like Celery/Redis queues in production)
- Rate limiting + observability
- Full pytest suite (5 tests) that runs both locally and inside Docker with real MongoDB
- Docker + docker-compose ready (one-command full stack)

This is the exact style of clean, testable, scalable Python backend I shipped daily at 99.99% uptime while scaling from 20 → 1000 rpm.


## Features
- POST `/extract` – Upload PDF/image → simulate DL/OCR/extraction pipeline → save to MongoDB
- GET `/results/{document_id}` – Retrieve saved extraction results
- Real MongoDB persistence (no in-memory fallback in Docker)
- Rate limiting (100/min per IP)
- Health check with DB status
- Full test coverage (local + Docker CI-style)

## Tech Stack
- **Python 3.14** + FastAPI + Uvicorn
- **MongoDB 7** + Motor (async)
- **Docker** + docker-compose
- **pytest** + httpx for testing
- Rate limiting with slowapi

## Quick Start (Recommended)

```bash
# 1. Start full stack (API + MongoDB)
docker compose up --build

# API available at http://localhost:8000
```

## Run Tests

### 1. Inside Docker (full production environment + real MongoDB – exactly like CI)
```bash
docker compose run --rm test
```

Expected output:
```
🚀 Running tests in Docker with real MongoDB...
tests/test_main.py .....                                             [100%]
✅ All 5 tests passed in Docker!
```

## API Examples

### 1. Extract a document
```bash
echo -n '%PDF-1.4 dummy test file for extraction' | \
curl -X POST \
     -F "file=@-;filename=test.pdf" \
     http://localhost:8000/extract
```

### 2. Get saved results
```bash
curl http://localhost:8000/results/test.pdf
```

### 3. Health check
```bash
curl http://localhost:8000/health
```


## Why this demo?
It shows the skills I used at Veryfi:
- Owned entire backend platform
- Scaled real-time APIs with strict latency & uptime SLAs
- Led async\sync services, databases, queues, and observability
- Wrote testable, production-ready code every day

Built as a public signal of current skills for X (Feb 2026).

---

**Valeriy Mukhtarulin**  
Platform / Back-end Lead  
valeriymukhtarulin@gmail.com  
LinkedIn: https://www.linkedin.com/in/valeriymukhtarulin  
GitHub: https://github.com/manycoding
```