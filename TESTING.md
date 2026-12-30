# Testing

## Backend

- pytest + pytest-django (`backend/tests/`, 36 tests)
- Ruff lint/format

Covered:

- Cross-tenant isolation (locations, stamps, memberships)
- QR token issue/consume/replay/expiry
- Stamp idempotency, purchase minimums, reversals
- Rewards unlock/redemption, staff capability enforcement
- Billing: plans, manual payment confirmation, invoices, grace/expiry, plan limits
- Notifications, merchant dashboard, platform analytics
- Admin endpoints (merchants, payments, audit logs) + RBAC denials
- Legal documents/acceptances, TOTP 2FA, password change, staff invites

Not yet covered:

- Payment provider webhooks (not implemented)
- Celery task tests (no tasks yet)
- Load/performance tests

## Frontend

- Vitest + Testing Library (5 tests: landing, login, register, invite accept)
- ESLint + TypeScript
- MSW and Playwright are installed but E2E specs are not written yet

## Commands

```bash
cd backend && .venv/bin/ruff check . && .venv/bin/ruff format --check . && .venv/bin/python -m pytest tests -q
cd frontend && npm run typecheck && npm run lint && npm run test && npm run build
```

## Required before production

- Playwright E2E for: register → enroll → QR stamp → reward redeem; merchant signup → program publish → billing subscribe
- MSW-based component tests for dashboard/cards/scan pages
- Webhook signature/idempotency tests when a payment provider is integrated
