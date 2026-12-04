# Early deployment smoke check

Attempted 2026-12-03 UTC, before extended UI implementation.

Intended arrangement: two Vercel projects rooted at `frontend/` (Next.js) and
`backend/` (FastAPI), with Next.js rewriting `/api/*` to server-only `BACKEND_URL`.
FastAPI's `main.py` function is configured for 95 seconds, allowing a 90-second
application deadline. No cross-request process state is required.

Commands: `vercel whoami`, then `vercel deploy --yes --cwd backend` using the
repository's pinned CLI 68.5.0. Both exited 1: no existing credentials found.
No temporary/anonymous deployment was created and no hosted success is claimed.

At the early attempt, unverified: real Vercel build, rewrite routing, valid/invalid hosted access-code
flow and request/function deadlines. This requires authenticated Vercel projects
and server environment configuration. See README.md for deployment steps.

## Authenticated follow-up

After the user made CLI authentication available, `vercel whoami` returned
`oeija`. Dedicated `99learn-api` and `99learn-web` projects were created in
`vincent-oeis-projects`; other projects were not modified.

- Frontend: [99Learn](https://99learn-web.vercel.app).
- Backend health: [99learn-api](https://99learn-api.vercel.app/api/health).
- Both remote deployments are READY for production. The Next.js remote build
  passed; the backend function reports Python 3.12 with an actual deployed
  timeout of **95 seconds**. The application source is commit `172d271`; the
  subsequent commit adds upload exclusions, the smoke script and evidence.
- OpenRouter key and shared code were sent via stdin to the backend project's
  encrypted production environment. The frontend has server-only `BACKEND_URL`.
  No credentials were included in uploaded source files; local OIDC files were excluded. Upload plans
  excluded test providers and local caches. No deployment protection settings
  needed to be weakened or changed.
- Direct backend and same-origin frontend health requests returned **200**.
  Missing/invalid codes returned **403** through both origins.

[HTTP/deployment metadata](hosted-smoke.json) and
[upload inputs](deployment-inputs.json) contain sanitized verification records.

Two separate manual hosted browser attempts were made, each with exactly one
generation request and no retry inside the application or smoke script:

| Attempt | Outcome | Browser request elapsed | Backend elapsed | Paid calls | Reported usage.cost sum (USD) |
|---|---|---:|---:|---:|---:|
| [First](hosted-browser-initial-failure.json) | HTTP 422; candidate withheld by deterministic validation; actionable error displayed | 10.094s | 9.438s | 2 | 0.017107 |
| [Second](hosted-browser.json) | Complete real Quiz/attempt/Result journey passed | 13.022s | 12.137s | 3 | 0.020905 |

The first candidate itself was not exposed or retained, so the exact failed
structural/reference/quote check remains unverified. The second returned five
Questions supported by five Sources and **14 distinct retained passages**, with
unknown Publication dates labelled honestly. The browser selected A for all
Questions and displayed **2/5 (40%)**. Incomplete submission was disabled;
correctness stayed hidden until submission. Expanded evidence and Source links
rendered on a 390px viewport without horizontal overflow. The shared code was
absent from sessionStorage. Five public client script assets were checked for
the actual configured key/code in the successful run (seven in the first run).

[Hosted Quiz screenshot](screenshots/hosted-quiz-mobile.png) and
[hosted Result screenshot](screenshots/hosted-result-mobile.png) were opened for
agent visual inspection. These are an actual hosted browser journey, not a
fixture or a replay. No human quality review is claimed.

Remaining verification limit: actual 90-second expiry was not deliberately
induced in production. A synthetic slow provider was not added to the public
app and an extra paid timeout was not forced. The deployed 95-second function
configuration is verified; application cancellation remains covered by the
provider-boundary test. Future provider availability and model quality are not
guaranteed by these two observations.

Review clarification: the two retained browser runs counted initiated form
submissions, not independently observed outgoing requests. Their records now
label that measurement method. The smoke script now counts actual outgoing
POSTs and asserts exactly one for future successful runs; no additional paid
request was made solely to rerun this instrumentation change. The upload
manifest's final ignore-file size/hash was also reconciled against the deployed
configuration and tracked application inputs checked against commit `172d271`.

## Subsequent PDF quote-validation repair

After the user reported repeated validation failures, backend `4473724` fixed
false rejection of quotes differing only in PDF whitespace. The same frontend
URL and code now use that corrected backend. [Repair evidence](quote-validation-fix.md)
records a deterministic real-response regression, 53 passing tests including the final canonical-length guard, independent
review and three consecutive fixed fresh hosted successes. Original deployment
records above remain historical observations, including their failures.
