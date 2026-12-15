---
name: kit-data
description: Database schema, migrations and API design. Use for schema changes, queries and endpoints.
---

- Constraints and foreign keys in the database; index real query patterns.
- Versioned migrations. Back up and state the rollback before destructive ones; get approval.
- Never run migrations or seeds against production without approval.
- Paginate lists, use transactions for multi-step writes, make retried writes and lifecycle commands idempotent.
- Separate shared state per actor/tenant before serializing writes to avoid contention and race conditions.
- One consistent error shape and status codes; no stack traces to clients.
