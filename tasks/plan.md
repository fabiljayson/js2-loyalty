# JS2 Loyalty Implementation Plan

Source: owner master prompt + approved Phase 1 report + owner-provided `DESIGN.md`.

## Capability map

| Module id | Responsibility | Depends on |
|---|---|---|
| identity-tenancy | Users, auth, sessions, 2FA, memberships, tenant context, RBAC, audit | — |
| merchant-management | Merchant profile, locations, branding, staff management | identity-tenancy |
| loyalty-engine | Programs, versions, rules, enrollment, cards, stamps, progress | merchant-management |
| qr-security | Dynamic QR tokens, validation, replay/expiry/revocation | loyalty-engine |
| rewards | Reward definitions, unlocks, redemptions, validity | loyalty-engine, qr-security |
| subscriptions-payments | Plans, subscriptions, payments, webhooks, invoices | merchant-management |
| notifications-analytics | In-app/email notifications, snapshots, dashboards | loyalty-engine, subscriptions-payments |
| legal-compliance | Legal documents EN/FR, versions, acceptance tracking | identity-tenancy |
| admin-ops | Super admin, global analytics, platform config | all above |

Build order: identity-tenancy → merchant-management → loyalty-engine → qr-security → rewards → subscriptions-payments → notifications-analytics → legal-compliance → admin-ops.

## Milestones

- M0 Foundation: repo, backend/frontend scaffold, Docker, env, CI, docs — DONE
- M1 Identity, tenancy, audit, legal foundation — DONE
- M2 Merchant management + loyalty configuration — DONE
- M3 QR + stamp/reward engine — DONE
- M4 Subscriptions + payments — DONE (manual payments; provider webhooks pending real credentials)
- M5 Dashboards, analytics, notifications, PWA — DONE (offline stamp queue not feasible with 60s single-use QR tokens)
- M6 Admin, compliance, hardening — DONE
- M7 QA + deployment preparation — PENDING

## Boundaries

- Never modify `DESIGN.md`, `AGENTS.md`, or `CLAUDE.md`.
- No production deploy without explicit authorization.
- No fake payment integrations or unverified feature claims.
- Frontend styling follows `DESIGN.md` only.
