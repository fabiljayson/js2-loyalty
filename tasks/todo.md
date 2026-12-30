# Task List

## M0 Foundation — completed

- [x] Repository initialized at `/home/fabiljayson/Projects/js2-loyalty`
- [x] Owner-provided `DESIGN.md`, `AGENTS.md`, `CLAUDE.md` present
- [x] Backend Django/DRF settings scaffold (`config.settings.{development,test,staging,production}`)
- [x] Frontend Vite React TS Tailwind scaffold with DESIGN.md tokens and PWA config
- [x] Docker Compose dev/prod files, Nginx config, env example, backup scripts
- [x] CI workflow, docs stubs, health endpoint, pytest/vitest wiring

## Verification evidence

- Backend: `manage.py check`, `ruff check`, `ruff format --check`, `pytest` passed
- Frontend: `npm run typecheck`, `npm run lint`, `npm run test`, `npm run build` passed
- Compose: `docker compose config -q` and prod config validation passed
- Production settings: `manage.py check` passed with required env vars

## Next

- [ ] M1: custom user model, auth, memberships, tenant context, RBAC, audit log, legal document/acceptance models
