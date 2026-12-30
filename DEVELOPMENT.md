# Development

## Backend

```bash
cd backend
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r requirements/dev.txt
.venv/bin/python manage.py check
.venv/bin/pytest
```

Settings modules: `config.settings.development`, `config.settings.test`, `config.settings.staging`, `config.settings.production`.

## Frontend

```bash
cd frontend
npm install
npm run dev
npm run typecheck
npm run lint
npm run test
npm run build
```

Use npm for this workspace.

## Docker

```bash
docker compose up --build
```

Production-style compose requires a populated `.env` and TLS certificates under `infra/docker/nginx/certs`.
