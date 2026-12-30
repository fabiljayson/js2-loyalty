# Deployment

No deployment has been performed. This runbook prepares for the first production deploy; it requires explicit owner authorization before execution.

## Environments

- Development: `docker compose up --build`
- Staging/production: `docker compose -f docker-compose.prod.yml --env-file .env up -d`

## Pre-deploy checklist

Secrets (generate real values, never reuse dev defaults):

- `DJANGO_SECRET_KEY` — `python -c "import secrets; print(secrets.token_urlsafe(50))"`
- `DATABASE_URL` — managed Postgres or compose `db` service
- `REDIS_URL` — Redis for cache/Celery broker
- `QR_TOKEN_PEPPER` — random 32+ byte secret
- `TWO_FACTOR_ENCRYPTION_KEY` — Fernet key (`python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`)

Configuration:

- `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS` set to the real domain(s)
- TLS certificates in `infra/docker/nginx/certs` (or terminate TLS upstream and set `SECURE_PROXY_SSL_HEADER`)
- `DEBUG=False`, strong `DJANGO_SETTINGS_MODULE=config.settings.production`

Data:

- Run migrations: `docker compose -f docker-compose.prod.yml exec backend python manage.py migrate`
- Create a superuser: `docker compose -f docker-compose.prod.yml exec backend python manage.py createsuperuser`
- Seed subscription plans and legal document versions (no public seed command yet — create via Django admin or shell)

Ops:

- Backup destination configured for `scripts/backup.sh`; run a restore test with `scripts/restore.sh`
- Monitoring: container healthchecks + uptime probe on `/api/v1/health/` (or `/health/`)
- Log aggregation for `backend` and `celery` services

## Deploy steps

```bash
cp .env.example .env   # fill production values
docker compose -f docker-compose.prod.yml --env-file .env build
docker compose -f docker-compose.prod.yml --env-file .env up -d
docker compose -f docker-compose.prod.yml exec backend python manage.py migrate
docker compose -f docker-compose.prod.yml exec backend python manage.py collectstatic --noinput
```

## Smoke tests after deploy

1. `GET /api/v1/health/` returns 200
2. Register a customer + merchant via API or UI
3. Full stamp flow: enroll → publish program → issue QR → staff stamp → reward unlock
4. Admin: approve merchant, confirm a manual payment, check `/admin/audit-logs`
5. `scripts/backup.sh` completes and `scripts/restore.sh` restores to a scratch DB

## Rollback

- App rollback: redeploy the previous image tag; migrations must be backward-compatible — take a DB backup before every deploy that includes migrations.
- Data rollback: `scripts/restore.sh` from the pre-deploy backup.

## Payment providers

MTN MoMo / Orange Money webhooks are not implemented. Do not advertise mobile-money billing until a provider is selected, credentials are configured, and webhook signature verification + idempotency tests exist.
