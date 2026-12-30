# Database

PostgreSQL is the system of record.

Planned conventions:

- UUID primary keys for public-facing entities
- Decimal for money
- timestamptz for timestamps
- Tenant-scoped foreign keys and composite indexes
- Append-only audit/payment webhook/transaction histories
- Non-destructive migrations only

Schema implementation has not started.
