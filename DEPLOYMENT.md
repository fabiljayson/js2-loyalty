# Deployment

No deployment has been performed.

## Environments

- Development: `docker compose up --build`
- Staging/production: `docker compose -f docker-compose.prod.yml --env-file .env up -d` after secrets, domain, TLS certs, backups, and monitoring are configured.

## Production requirements before deploy

- Real `DJANGO_SECRET_KEY`, `DATABASE_URL`, `REDIS_URL`, `QR_TOKEN_PEPPER`, `TWO_FACTOR_ENCRYPTION_KEY`
- TLS certificates in `infra/docker/nginx/certs`
- `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`
- Backup destination and restore test
- Payment provider credentials only after provider selection
- Explicit owner authorization
