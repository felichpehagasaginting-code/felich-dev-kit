---
name: kit-ship
description: Final verification before declaring work done or deploying. Use after medium and large tasks.
---

Report each as PASS, FAIL or NOT TESTED, with evidence.
1. Requirements in the request or spec are met.
2. Lint, typecheck, tests, build.
3. UI at 375px and 1440px, all states, keyboard.
4. Security checklist for touched areas; no secrets in the diff.
5. Review your own diff: remove debug logs, unused code, unrelated changes.
6. README and `.env.example` updated.
7. For deploys: migration and rollback plan, error monitoring.
