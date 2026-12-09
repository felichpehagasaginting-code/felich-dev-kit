---
name: kit-code
description: Clean, maintainable, non-slop code. Use for every code change, bug fix or refactor.
---

- Match the repo's patterns. Simplest solution that meets the requirement.
- No speculative abstractions, unused files, dead code or drive-by refactors.
- Comments explain why, not what.
- Strict types; validate data at boundaries. No `any` to silence errors.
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
