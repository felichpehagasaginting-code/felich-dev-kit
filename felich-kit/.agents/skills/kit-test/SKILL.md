---
name: kit-test
description: Unit, integration and end-to-end testing. Use when adding features, fixing bugs or touching critical flows.
---

- Unit test logic, integration test API and database, E2E (e.g. Playwright) only for critical flows: login, payment, main task.
- Cover the failure path and permission denial, not only success.
- Test behavior, not implementation: assert what callers/users observe so tests survive internal refactors and catch broken contracts. No real external services or production data.
- Use the repo's test runner; ask before adding one.
- For strict TDD or end-to-end app verification, escalate to global `tdd` or `create-verification-skill`.
