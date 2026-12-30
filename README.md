# JS2 Loyalty

JS2 Loyalty is a multi-tenant SaaS digital loyalty management platform owned by JS2 Tech, targeting merchants in Yaoundé, Cameroon.

## Status

M0–M6 implemented: full loyalty engine, QR stamping, rewards, subscriptions, notifications, admin console, and web app. See `CHANGELOG.md` and `tasks/plan.md`.

## Features

- **Customers**: register, enroll in loyalty programs, view stamp cards, display single-use QR tokens, track rewards, in-app notifications
- **Merchants**: onboarding + approval, locations, loyalty programs (draft → publish), reward definitions, staff invites with capability profiles, dashboard analytics, billing (plans, manual payments, invoices), team management
- **Staff**: camera QR scanning for stamps and reward redemption, purchase amounts, location-scoped permissions
- **Platform admin**: merchant approve/suspend, manual payment confirmation, platform analytics, audit log
- **Security**: TOTP 2FA, recovery codes, password change, audit logging, hashed QR tokens (60s TTL, single-use), tenant isolation

## Stack

- Backend: Django, Django REST Framework, PostgreSQL, Celery, Redis
- Frontend: React, Vite, TypeScript, Tailwind CSS, TanStack Query, React Hook Form, Zod, Recharts
- Infra: Docker, Docker Compose, Nginx
- Design authority: `DESIGN.md`

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

Frontend dev server: `http://localhost:5173`  
Backend API: `http://localhost:8000`  
OpenAPI docs: `http://localhost:8000/api/docs/`

Without Docker:

```bash
cd backend && .venv/bin/python manage.py runserver   # see DEVELOPMENT.md
cd frontend && npm run dev
```

## Repository layout

- `backend/` Django project (`apps/` per domain)
- `frontend/` Vite React app (`src/features/` per screen)
- `infra/` Nginx and deployment assets
- `scripts/` backup/restore helpers
- `docs/` architecture, security, deployment, testing docs
- `tasks/plan.md` milestone tracker

## Rules

- Do not modify `DESIGN.md`, `AGENTS.md`, or `CLAUDE.md`.
- Do not commit secrets.
- Do not claim integrations work until implemented and tested (payment provider webhooks are not yet implemented).
