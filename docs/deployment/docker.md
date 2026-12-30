# Docker

Development:

```bash
docker compose up --build
```

Services: PostgreSQL, Redis, Django backend, Celery worker, Celery beat, Vite frontend.

Production-style:

```bash
docker compose -f docker-compose.prod.yml --env-file .env up -d --build
```

Nginx serves the built frontend and proxies `/api/`, `/health/`, and `/static/` to Django.
