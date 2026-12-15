---
name: kit-debug
description: Systematic debugging. Use for any bug, crash, failing build or unexpected behavior.
---

1. Reproduce and record exact steps and error.
2. Read logs and the stack trace; check recent changes.
3. State one hypothesis and how to disprove it.
4. Change one thing at a time.
5. Fix the root cause at the first place the system went wrong (a downstream guard is only a fix when the contract allows bad input), add a regression test, remove temporary logs.
After 2 failed fixes sharing the same premise, stop, revert them, write the premise down and test it directly before trying another fix.
