---
name: kit-security
description: Defensive security checklist. Use when touching input, auth, database, API, file upload, secrets or dependencies.
---

- Secrets only in env or a secret manager; never in client code, logs or git. Keep `.env.example`.
- Check authentication AND ownership on the server for every request.
- Validate input with a schema. Parameterized queries or ORM only.
- Escape output; no raw HTML from users.
- Hash passwords with argon2 or bcrypt. Cookies httpOnly, secure, sameSite; CSRF protection.
- Rate limit login, AI and other costly endpoints.
- Uploads: check type and size, rename, store outside executable paths.
- Firebase or Supabase: deny by default, test the rules.
- New dependency: confirm the package really exists and is maintained, commit the lockfile, run an audit.
- Report findings with severity; do not hide them.
