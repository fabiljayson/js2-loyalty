# Security

Foundation security posture is planned, not complete.

Planned controls:

- Server-side RBAC and tenant-aware authorization
- UUID public identifiers
- Short-lived QR tokens stored as HMAC hashes
- Idempotency keys for loyalty/payment mutations
- Atomic transactions and unique constraints
- Session cookies with CSRF for browser auth
- 2FA for privileged accounts
- Security headers, restrictive CORS, rate limits
- Webhook signature verification and duplicate protection
- Secret scanning and dependency audits in CI

Do not mark checklist items complete without evidence.
