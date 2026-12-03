# Early deployment smoke check

Attempted 2026-12-03 UTC, before extended UI implementation.

Intended arrangement: two Vercel projects rooted at `frontend/` (Next.js) and
`backend/` (FastAPI), with Next.js rewriting `/api/*` to server-only `BACKEND_URL`.
FastAPI's `main.py` function is configured for 95 seconds, allowing a 90-second
application deadline. No cross-request process state is required.

Commands: `vercel whoami`, then `vercel deploy --yes --cwd backend` using the
repository's pinned CLI 68.5.0. Both exited 1: no existing credentials found.
No temporary/anonymous deployment was created and no hosted success is claimed.

Unverified: real Vercel build, rewrite routing, valid/invalid hosted access-code
flow and request/function deadlines. This requires authenticated Vercel projects
and server environment configuration. See README.md for deployment steps.
