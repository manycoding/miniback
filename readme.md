# X Demo Backend – Scalable Document Processing API

Small but production-pattern demo that mirrors the architecture I ran at Veryfi (Platform Lead 2023-2025):
- FastAPI + async
- Background tasks (simulates extraction queue)
- Rate limiting & basic observability
- Docker-ready
- Designed to scale from 20 → 1000+ rpm with K8s + Redis/Celery in prod

This is the exact style of code I shipped and owned end-to-end for 2.5+ years at 99.99% uptime.

Run locally:
docker compose up --build