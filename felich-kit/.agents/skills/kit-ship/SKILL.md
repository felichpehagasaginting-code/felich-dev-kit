---
name: kit-ship
description: Final verification before declaring work done or deploying. Use after medium and large tasks.
---

Report each as PASS, FAIL or NOT TESTED, with evidence.
1. Requirements in the request or spec are met; verify against the real running artifact, not assumptions.
2. Lint, typecheck, tests, build.
3. UI at 375px and 1440px, all states, keyboard.
4. Security checklist for touched areas; no secrets in the diff.
5. Check blast radius beyond the diff (callers, configs, downstream jobs); remove debug logs, unused code, unrelated changes.
6. Any reported performance/benchmark number includes workload, baseline, and repeatability notes (`benchmark-checklist`).
7. README and `.env.example` updated.
8. For deploys: migration and rollback plan, error monitoring.
