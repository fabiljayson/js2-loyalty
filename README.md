# JS2 Loyalty

JS2 Loyalty is a multi-tenant SaaS digital loyalty management platform owned by JS2 Tech, targeting merchants in Yaoundé, Cameroon.

## Status

Foundation scaffold only. Feature implementation has not started.

## Stack

- Backend: Django, Django REST Framework, PostgreSQL, Celery, Redis
- Frontend: React, Vite, TypeScript, Tailwind CSS, TanStack Query, React Hook Form, Zod, Recharts
- Infra: Docker, Docker Compose, Nginx
- Design authority: `DESIGN.md`

## Quick start

```bash
cp .env.example .env
# edit .env only for local overrides; defaults are development-only
docker compose up --build
```

Frontend dev server: `http://localhost:5173`  
Backend API: `http://localhost:8000`  
OpenAPI docs: `http://localhost:8000/api/docs/`

## Repository layout

- `backend/` Django project
- `frontend/` Vite React app
- `infra/` Nginx and deployment assets
- `scripts/` backup/restore helpers
- `docs/` architecture, security, deployment, testing docs

## Rules

- Do not modify `DESIGN.md`.
- Do not commit secrets.
- Do not claim integrations work until implemented and tested.
