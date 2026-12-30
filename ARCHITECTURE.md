# Architecture

## Boundaries

- `backend/config` contains Django settings, root URLs, WSGI/ASGI, Celery app.
- `backend/apps` will contain business domains: accounts, tenants, merchants, staff, customers, loyalty, rewards, qr_codes, subscriptions, payments, notifications, analytics, audit, legal.
- `backend/common` contains cross-cutting helpers only.
- `frontend/src/features` contains product areas; `frontend/src/api` contains typed API clients.

## Tenancy

Planned tenant root: `Merchant`. Tenant-scoped data must be filtered server-side and protected by permissions, queryset scoping, database constraints, and cross-tenant tests.

## Design

`DESIGN.md` is the source of truth for visual design: Sky blue Liquid Glass direction, Montserrat, WCAG 2.2 AA, mobile-first, reduced-motion and non-blur fallbacks.

## Async

Celery + Redis are reserved for email notifications, analytics snapshots, subscription expiration/reminders, reward expiry, and backup hooks.
