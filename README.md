# 99Learn

Generate and complete a five-Question easy English Quiz about property valuation
fundamentals. Inspect the Result, explanations, retained Evidence passages and
Source metadata after submitting. This implements [issue #2](https://github.com/vincentoei/99Learn/issues/2),
not the full parent MVP: free-text Topics, ten Questions, other Difficulties,
exports, and public saved-example playback belong to later slices.

## Local run

Tested with Node **20.20.2**, npm **10.8.2**, Python **3.12.13**, and uv **0.11.14**.
Direct dependency versions are pinned; commit lockfiles make installs repeatable.

```bash
npm ci --prefix frontend
uv sync --locked --directory backend
# If .env does not exist yet:
cp -n .env.example .env
```

Edit root `.env`: set `OPENROUTER_API_KEY` and choose a `DEMO_ACCESS_CODE`.
Both are server-only, ignored by Git, and never compiled into the frontend.
`OPENROUTER_MODEL` is optional; the default is `openai/gpt-5.4-mini`.
Use a provider key with a spending limit consistent with the project's US$10
budget. The application bounds calls per attempt; it does not enforce an
account-wide or concurrent-request spending limit.

```bash
./scripts/dev.sh
```

Open **http://127.0.0.1:3000** and enter your chosen demo code. FastAPI listens
on **http://127.0.0.1:8000**; `/api/health` reports readiness, `/docs` shows the API.
Ctrl+C stops both processes. Alternatively, run these in separate terminals:

```bash
uv run --no-env-file --directory backend python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
npm --prefix frontend run dev
```

Next.js rewrites same-origin `/api/*` to FastAPI. For a different backend set
server-only `BACKEND_URL` when starting/building Next.js; the local default is
`http://127.0.0.1:8000`. Do not point it at the frontend itself.
No database is required. Quiz, answer key and selections live in browser
`sessionStorage`, survive reload in that tab, and are cleared by “Start another
Quiz” or the end of the browser session. The access code is not stored there.
Browser inspection can reveal the answer key: this is the agreed self-study
trade-off, not secure examination software.

## Generation contract

`POST /api/quizzes`, body `{}`, header `X-Demo-Code: <your code>` requests the
fixed Topic, five Questions and easy Difficulty. Missing or invalid codes are
rejected in FastAPI before any provider request. Other Topic/count/Difficulty
values are rejected in this slice. Responses distinguish `success`,
`access_denied`, `evidence_shortfall`, `invalid_candidate`, `provider_failure`
and `timeout`; failures never include a candidate Quiz. Validation rejections
include a safe `validation_check` code without quotes, Questions or credentials.

1. One research call uses the OpenRouter web plugin with **explicit Exa** and
   at most five results. Only returned `url_citation.content` is evidence;
   assistant-written research prose is discarded.
2. Retain Source URL/title, retrieval time, stable content-derived Source and
   passage IDs, and provider `published_date` when it is a valid nonfuture ISO
   date; otherwise Publication date is `null`/“unknown”. Split `[...]`, standalone
   `...` and `…` gap markers. Retain at most 1,600 characters of each continuous
   span and 16,000 characters total, preserving the exact retained substring.
   This does not imply the complete Source was inspected.
3. A separate schema-constrained generation call creates five Questions. Pydantic
   validates exact count, four distinct choices A–D, a valid correct-answer ID,
   explanations and unique Question wording/IDs. Each Citation selects a passage ID
   from an enum of the retained evidence. The server independently rejects unknown
   IDs and attaches the corresponding Source and full passage verbatim; the model
   cannot supply a quote or Source ID. Each passage remains continuous and bounded.
4. A separate schema-constrained model review checks support, ambiguity,
   distinct learning points, easy English and Source suitability for all five
   Questions. Every check must pass. Model review remains fallible; deterministic
   attaching a genuine passage alone does not establish factual support.

At most **three paid calls**, no automatic retries or repair, a **90-second
application deadline**, **1 MB** response limit per call, and output-token limits
of **1,500 / 6,500 / 2,200** for research/generation/review. Low reasoning effort,
required parameter support and no provider fallback are explicit. Temperature
is omitted because the selected model does not advertise support. Timings,
actual model/provider, settings and available numeric usage/cost are returned
without prompts, credentials or arbitrary provider error bodies.

Actual prompts are constants in [backend/pipeline.py](backend/pipeline.py).
The starting model is a configurable latency/cost candidate, not a quality
benchmark winner. The actual live results and initial failed setting are in
[the acceptance evidence](docs/evidence/issue-2.md). A false rejection caused by
PDF line wrapping is documented in [the historical quote fix](docs/evidence/quote-validation-fix.md).
The subsequent genuine paraphrase rejection and passage-selection repair are in
[the CI and rejection follow-up](docs/evidence/ci-and-citation-selection.md).

Python's [OpenAPI contract](docs/api.openapi.json) generates the frontend types:

```bash
uv run --no-env-file --directory backend python ../scripts/export_contract.py
npm --prefix frontend run contract
```

## Verification

```bash
uv run --no-env-file --directory backend python -m pytest
uv run --no-env-file --directory backend mypy main.py models.py provider.py pipeline.py
uv run --no-env-file --directory backend ruff check .
npm --prefix frontend run typecheck
npm --prefix frontend test
npm --prefix frontend exec -- playwright install chromium
npm --prefix frontend run test:browser
npm --prefix frontend run build
```

Browser tests start both local servers and substitute **only OpenRouter**,
exercising the real API pipeline and Next.js rewrite. The loading/failure test
substitutes the browser network response separately. Synthetic `example.org`
fixtures are deliberately labelled in code and are not live generation evidence.
Do not run a paid backend on ports 8000/3000 during browser tests; tests refuse
to reuse existing servers.

To make **one paid live attempt** and overwrite `docs/evidence/live-probe.json`:

```bash
uv run --no-env-file --directory backend python ../scripts/live_probe.py
```

The probe records only sanitized response/evidence/usage, never request headers.
To make one paid browser smoke request through the hosted frontend and retain
its actual response and screenshots (requires installed Playwright Chromium):

```bash
node scripts/hosted_browser_smoke.mjs https://99learn-web.vercel.app
```

That script has no retry loop. A rejected candidate is recorded as a failed
attempt and never treated as a successful Quiz.
Do not confuse fixture passes, model judgments, or agent inspection with human
review. No human quality review has been performed or claimed in this slice.

## CI

[GitHub Actions CI](.github/workflows/ci.yml) runs on pull requests to `main`,
pushes to `main`, and manual dispatch:

- **API:** locked Python installation, public API/provider-boundary tests,
  strict Python typechecking and Ruff.
- **Frontend:** locked npm installation, independent Score tests, TypeScript
  checking and a production Next.js build.
- **Browser and contract:** regenerates the shared OpenAPI/TypeScript contract
  and rejects drift, then runs Chromium against the local Next.js/FastAPI flow
  with a fixture provider. Screenshots and failure traces are retained for seven days.

CI uses the pinned Node/Python/uv versions and immutable action revisions. It
needs no OpenRouter, shared-demo-code or Vercel secrets and makes no paid provider
requests. Live-provider probes remain explicit manual commands; a green fixture
run does not establish provider availability or Question quality.

## Vercel deployment

Two projects from this repository:

- Backend root: `backend/`, FastAPI framework, `main:app`. Set
  `OPENROUTER_API_KEY`, `DEMO_ACCESS_CODE` and optionally `OPENROUTER_MODEL` as
  server environment variables. The root local `.env` is not part of this project.
  Python function `main.py` has `maxDuration: 95` in `backend/vercel.json`.
- Frontend root: `frontend/`, Next.js framework. Set server-only `BACKEND_URL`
  to the backend's HTTPS origin **before building**, then deploy the frontend.
  Requests use same-origin rewrites; no public provider key or CORS bypass is needed.

Authenticate with the pinned CLI (`frontend/node_modules/.bin/vercel login`),
link/deploy each project, then verify health and missing/invalid codes through
both backend and frontend URLs before attempting one valid paid request. Check
function logs and the 90-second timeout response in the actual deployment.
If deployment protection blocks inter-project requests, configure supported
access for that rewrite in Vercel before treating the arrangement as working.

The live demo is [99Learn on Vercel](https://99learn-web.vercel.app), backed by
[99learn-api](https://99learn-api.vercel.app/api/health). Use the shared code
provided by the demo owner (locally, `DEMO_ACCESS_CODE` in ignored `.env`).

After CLI authentication became available, both projects deployed successfully.
Hosted health/routing, denied codes, and a complete real generation/attempt/Result
browser journey were verified. The backend deployment reports Python 3.12 and a
95-second function timeout. The initial authentication failure and a withheld
hosted candidate are retained in [deployment smoke evidence](docs/evidence/deployment-smoke.md).
Actual 90-second deadline expiry was not deliberately induced on the hosted
provider path; provider-boundary tests cover cancellation.

Provider implementation follows [OpenRouter web search](https://openrouter.ai/docs/guides/features/plugins/web-search)
and [structured output](https://openrouter.ai/docs/guides/features/structured-outputs).
Deployment configuration follows [Vercel FastAPI](https://vercel.com/docs/frameworks/backend/fastapi),
[function duration](https://vercel.com/docs/functions/configuring-functions/duration)
and [external rewrite limits](https://vercel.com/docs/limits#proxied-request-timeout).
