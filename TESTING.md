# Testing

## Backend

- pytest + pytest-django
- Ruff lint/format
- Planned coverage: loyalty engine, QR security, payments/subscriptions, tenant isolation, RBAC, legal acceptance

## Frontend

- Vitest + Testing Library
- ESLint + TypeScript
- Planned: MSW API mocks, Playwright E2E for critical flows

## Required future tests

- Cross-tenant access
- QR replay/expiry/revocation
- Payment webhook signature/idempotency
- Subscription lifecycle and grace enforcement
- Legal acceptance tracking
