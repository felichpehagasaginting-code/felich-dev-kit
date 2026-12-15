---
name: kit-code
description: Clean, maintainable, non-slop code. Use for every code change, bug fix or refactor.
---

- Match the repo's patterns. Smallest change that solves the problem; delete dead code and unused paths before adding new ones.
- Minimize reader load: avoid unnecessary layers, wrappers or speculative abstractions.
- Comments explain why, not what.
- Model the domain with strict types; make illegal states unrepresentable. No `any` or unchecked casts to silence errors.
- Concentrate validation and error handling at system boundaries (CLI, config, API, DB); avoid redundant defensive checks inside trusted internal code.
- When replacing an internal API, migrate all callers and delete the legacy API in the same change.
- Handle errors where you can act on them. No empty catch, no fake fallback data.
- Bugs: reproduce first, add a test that fails, then fix.
- Never delete or weaken a test to make it pass.
- Small commits, Conventional Commits.
- Watch for N+1 queries, unbounded lists, oversized client bundles.

## Rust
- Avoid `.unwrap()` and `.expect()` in production paths; propagate errors with `Result` and `?`.
- Keep `cargo fmt` and `cargo clippy --all-targets -- -D warnings` clean.
- Prefer borrowing (`&T`, `&str`, `&[T]`) over unnecessary `.clone()`; document every `unsafe` block with a `// SAFETY:` comment.
- Commit `Cargo.lock` for binaries/apps; audit new crates before shipping.
