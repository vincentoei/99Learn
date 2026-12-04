# 99Learn

Generate an English property Quiz from a free-text Topic, with five or ten
Questions and easy, medium or hard Difficulty. Clarify geography and requested
market periods, complete the Quiz, and inspect the Result with retained Evidence
passages and Source metadata. This implements [issue #2](https://github.com/vincentoei/99Learn/issues/2),
[issue #3](https://github.com/vincentoei/99Learn/issues/3), [issue #4](https://github.com/vincentoei/99Learn/issues/4),
[issue #5](https://github.com/vincentoei/99Learn/issues/5), and
[issue #6](https://github.com/vincentoei/99Learn/issues/6).

[Issue #7 evaluation and submission evidence](docs/evaluation/README.md) retains
six fixed live requests, separate controlled cases, exact prompts and three real
Quizzes. **Vincent’s original 15/15 review is retained.** Targeted prompt/review changes,
replacement Quizzes and a conservative budget reconciliation are complete.
Vincent reviewed all 15 generated replacements and requested eight targeted
revisions. Seven passed Questions are unchanged; Vincent personally approved the eight
editorial revisions on 2026-12-04, and all three hosted examples are verified; the evidence ledger records actual status.

## Local run

Tested with Node **22.23.5**, npm **10.8.2**, Python **3.12.13**, and uv **0.11.14**.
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

Open **http://127.0.0.1:3000**, choose **Start Quiz**, then **Play saved example**, or enter your
chosen demo code to generate a new Quiz. FastAPI listens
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

## Saved example and downloads

Choose one of three real five-Question easy Quizzes under **Saved Quiz**, then
**Play saved example**: valuation fundamentals, a second valuation Quiz, or
handling buyer objections. Each opens the same Quiz/Result journey. No demo code, provider key,
generation credits or paid calls are needed for playback. Both local servers
must be running; provider configuration is optional for this path.
The public `GET /api/examples/{example_id}` endpoint accepts `valuation-fundamentals`,
`professional-skills` or `buyer-objections` and validates the
retained Quiz schema, counts, identifiers, distinct Questions/choices and
Citation references/verbatim quotes using the same final Quiz contract as live
generation. Missing or malformed records return HTTP 503 `example_unavailable`;
the interface reports failure without starting a Quiz or generating substitutes.
Loading does not rerun model review or apply today's freshness window to old data.

The [structured record](backend/examples/valuation-fundamentals.json) and
[readable version](backend/examples/valuation-fundamentals.md) retain the Topic,
original model/settings, generation timestamp, date/period context, Sources
and passages from real bounded API attempts. Each provenance link identifies
the generation record or disclosed editorial revision manifest. The two valuation
examples include eight targeted Codex edits after Vincent’s review; raw generated
versions are archived. Earlier model approval is not claimed for these edits. The interface labels it saved and preserves its
original context rather than presenting the evidence as refreshed or current.
Synthetic provider fixtures used by other tests are not presented as real examples.
The two additional [structured/readable records](docs/evaluation/README.md#three-replacement-quizzes)
include a final fixed-set success and explicitly recorded release follow-ups.
The original examples and Vincent’s original annotations are archived separately.
All three reviewed examples are deployed and playable on the public demo.
Exact generated/editorial provenance and original negative findings remain public.

**Download Quiz JSON** is available during the Quiz and on the Result screen.
It includes the answer key (also before submission), explanations, Sources and
evidence. **Download Result JSON** becomes available after submission and adds
selections, deterministic Score and submission time. Both use a `schema_version: 1`
envelope with `kind`, `origin` and the complete `quiz`; Result exports also contain
`result: { selections, score, submitted_at }`. Older pre-export sessions have an
unknown (`null`) submission time rather than an invented timestamp. Exports
contain no access-code field, provider credentials, request headers or offer token.

Downloads retain **local copies** independently of the tab. Browser session
state does not provide accounts, shared Quiz links, persisted server history or
cross-device continuation. There is no import/resume-from-export feature.
See [issue #5 acceptance evidence](docs/evidence/issue-5.md) for verification
and remaining limits.

## Evaluation and submission

[The issue #7 evidence index](docs/evaluation/README.md) separates actual live
outcomes, automated checks, model judgments and Vincent’s personal annotations with
denominators. It includes fixed free/paid rerun commands, real failures,
observed model rationale, budget metadata and a criterion-by-criterion ledger.
[Assessment-field text](docs/evaluation/assessment.md) includes the actual
system and expanded user prompts inline; [prompt disclosure](docs/evaluation/prompts.md)
also retains schemas and settings. Controlled repair capture is labeled separately
from real generation. [The personal review checklist](docs/evaluation/owner-review.md)
retains Vincent’s original annotations and known baseline findings. The
[replacement review packet](docs/evaluation/remediation/editorial-review.md) retains
Vincent’s passing re-review of all eight edits and the seven unchanged passes.

## Generation contract

`POST /api/quizzes`, header `X-Demo-Code: <your code>`, accepts:

```json
{
  "topic": "Singapore housing prices",
  "count": 5,
  "difficulty": "medium",
  "geography": "Singapore",
  "temporal_scope": "historical",
  "period": "Q1 2020",
  "refinement": "Private residential price index"
}
```

An empty body still requests the default valuation Topic, five Questions and
easy Difficulty. Only integer counts 5/10 and easy/medium/hard are supported.
Missing/invalid access codes are rejected before provider work.
The interface sends its selected `temporal_scope` (`timeless`, `current`, or
`historical`). Historical mode requires a Reporting period containing a year
before paid work. A Topic that conflicts with the selected mode returns
clarification before research. API callers that omit the mode retain automatic
scope classification.

1. A schema-constrained scope check extracts geography and historical periods
   only from explicit input. Explicit geography and period form fields are
   preserved independently of classifier omissions. A supplied period on a Topic classified as timeless returns a period clarification
   before research: remove the year for general principles or specify the dated
   rules/market facts in the Topic. The year is never silently discarded.
   Missing geography for local Topics returns
   `clarification`; fill in geography on the same screen and explicitly submit
   again with retained settings. Out-of-domain requests return `out_of_domain`
   with property examples and stop before research. The exact unrefined default
   Topic uses its known timeless scope without a classification call.
2. Research uses OpenRouter's web plugin, explicit Exa and at most five results.
   Only returned `url_citation.content` is evidence; assistant prose is discarded.
   Prefer government/statistical or established research material for markets
   and attributable industry material for skills. Search rank is not authority.
3. Retain URLs, titles, retrieval timestamps and stable Source/passage IDs.
   Verify nonfuture Publication dates from provider metadata, explicit publication
   labels in returned passages, or the source page's publication metadata.
   Dates retain their exact supporting value and source URL. Current-market
   requests may make up to five unpaid, bounded HTTPS page checks for missing
   dates, inside the existing deadline; these inspect date metadata, not additional
   question evidence. URA media releases also support the release date immediately
   below a matching article heading. Updated/retrieved dates and URL years never
   establish publication. Inaccessible, ambiguous or undated sources stay unknown.
   Keep disjoint excerpts separate, with at most
   1,600 characters per passage and 16,000 in total. Full Sources are not inspected.
4. Unspecified/current markets require Publication dates in the inclusive
   preceding 90 days. The independent review extracts Reporting periods from
   selected passages; their ends must also fall within that window and cannot be
   future. Supported current-period formats are full English month/year, `Qn YYYY`,
   `nQYYYY`, an ordinal quarter such as `3rd Quarter 2026`,
   four-digit year, or ISO date; other formats fail closed. Historical periods
   must match explicit input and appear in the selected evidence. Timeless skills
   may use undated Sources. Retrieval time never substitutes for either date.
5. Generation selects passage IDs; the server attaches passages verbatim and
   validates count, four distinct A–D choices, answer IDs and unique Questions.
   Independent model review gates support, ambiguity, distinct learning points,
   English, Source suitability, Difficulty, Topic context and consistent scopes.
   Review classifies the actual reasoning as identify/interpret/apply with a
   short rationale; the server requires the type to match easy/medium/hard
   even when the reviewer reports `matches_difficulty: true`.
   Market passages must include geography, segment, metric and Reporting period.
   Publisher, authority and suitability assessments remain visible in the Result.
6. At most one repair/re-review uses the same evidence, and only if both calls
   fit the hard five-call allowance. Scoped requests normally take four calls;
   a semantic failure after scope checking normally stops rather than exceeding the cap.
   For a ten-Question draft with at least five individually passing Questions, the
   remaining fifth call can independently review five selected Questions as a set.
   Only a fully approved reduced set with valid Source context becomes an explicit
   five-Question offer; rejection or incomplete review never publishes it.
   Structural failures can still fit a repair/re-review in five calls. The
   unrefined default normally takes three calls and can fit a semantic repair.
7. Ten-Question requests may produce exactly five independently validated and
   reviewed Questions. The API returns `offer_five`, a message and a signed,
   request-bound offer token valid for ten minutes, without starting a Quiz.
   Explicit acceptance sends the original request with `accept_five_token` and
   publishes those five without another provider call. A changed/expired offer
   is rejected. Requested count 10 and accepted count 5 stay visible in Quiz/Result.
   Fewer than five never produces an offer or a partial Quiz. Tokens carry the
   answer key under the same browser-inspectable self-study trade-off as a Quiz.

Easy identifies explicit facts/principles; medium interprets/compares supported
information; hard applies a supported principle in a short scenario. Review
remains fallible and cannot guarantee factual correctness, Source authority,
classification accuracy or Difficulty quality. Missing metadata is withheld
rather than guessed; conservative gates can reject otherwise suitable material.

Responses distinguish `success`, `clarification`, `out_of_domain`, `offer_five`,
`access_denied`, `evidence_shortfall`, `invalid_candidate`, `provider_failure`,
`credits_exhausted`, `refused`, `incomplete_output`, `call_limit` and `timeout`.
Failures never include a candidate Quiz. The screen retains input; editing makes
no provider request, and recovery always needs explicit submission.

At most **five paid attempts**, including failures, with no transport retry or
model fallback, a **90-second shared deadline**, and **1 MB** per provider response.
Output limits: scope 700, research 1,500; generation/repair 6,500 for five
Questions or 10,000 for ten; review 6,000 for five or 9,000 for ten. A reduced-set
review uses 6,000. These include reasoning where the provider counts it, so
completion is still not guaranteed. Ten-Question attempts may cost more than
the earlier configuration. Requests receive only the remaining deadline. Low reasoning for scope/research and medium for generation/review/repair,
required parameter support and no fallback are explicit. Temperature is omitted.
Sanitized timing, model/provider and numeric usage/cost metadata are returned.
Call records also retain an allowlisted finish reason and available reasoning-token
counts. Incomplete output identifies its stage; quality rejection that cannot fit
repair/review reports `call_limit` with the failed check, while missing qualifying
evidence remains `evidence_shortfall`. No provider response body or credentials
are included in these diagnostics. Older saved records keep their original metadata.

Spending targets are **US$6 development/evaluation, US$3 demo, US$1 reserve**.
Leave headroom: stop development around US$5.50 and demo around US$2.50; use a
shared development/demo key with a lifetime cap no higher than US$9 to protect
the reserve. A separate demo key capped at US$2.50 already provides US$0.50
headroom against the demo target; retain that smaller cap.
These are planning controls, not exact billing guarantees: concurrent requests,
search charges, reporting delay and provider enforcement can affect actual cost.
The app's per-attempt allowance does not enforce these phase/account budgets.
Current numeric usage, verified controls and outstanding provider configuration
are recorded in [issue #3 evidence](docs/evidence/issue-3.md).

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
uv run --no-env-file --directory backend mypy main.py models.py provider.py pipeline.py offers.py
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

To probe scoped input, add `--request-json /path/to/request.json --output
/path/to/evidence.json`. Keep credentials out of the request file. Issue #4's
[acceptance evidence](docs/evidence/issue-4.md) separates fixture results from
actual live outcomes and records remaining verification limits.

The probe records only sanitized response/evidence/usage, never request headers.
To make one paid browser smoke request through the hosted frontend and retain
its actual response and screenshots (requires installed Playwright Chromium):

```bash
node scripts/hosted_browser_smoke.mjs https://99learn-web.vercel.app
```

That script has no retry loop. A rejected candidate is recorded as a failed
attempt and never treated as a successful Quiz.
Do not confuse fixture passes, model judgments, or agent inspection with human
review. [Vincent’s personal review](docs/evaluation/owner-review.md), dated
2026-12-04, covers 15/15 saved Questions and records unresolved quality issues.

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

### Reviewer walkthrough

1. Open the demo, choose **Start Quiz**, then **Play saved example**. This path needs no code
   or credits. Select answers, use Previous/Next or the numbered navigation,
   answer every Question, and submit. Expand Source evidence on the Result.
2. Download Quiz JSON at any point, or Result JSON after submission. The Quiz
   file includes the answer key. These files are local records, with no import
   or cross-device continuation; the active attempt remains in the current tab.
3. To try live generation, obtain the shared code directly from the demo owner
   through a private channel. The owner should send the demo URL and code
   separately from public repository/issues/evidence, and never send the provider
   key. Locally, choose your own code in root `.env`; on Vercel, configure it
   only on the backend project and redeploy after changing it.
4. Start with the default valuation Topic and five/easy Questions. Other Topic
   examples appear beside the input. Provide geography for local rules/markets
   and a Reporting period for historical markets. Editing is free; submission
   starts a request. Clarification, shortfall and provider errors retain input.
   Accepting an offered five-Question Quiz is explicit. If credits or generation
   are unavailable, follow the saved-example link in the error.

The shared code gates spending; it is not employee authentication. Keep a
provider spending cap and avoid distributing the code publicly. The application
does not enforce an account-wide spending limit. Session storage is not a secure
exam boundary: the answer key is inspectable, and closing the browser session
can discard the attempt.

Issue #6 deployed both projects on **2026-12-04**. Current deployment IDs,
source hashes, actual public routing/code checks, saved playback/exports and
live-generation findings are in [issue #6 acceptance evidence](docs/evidence/issue-6.md).
The subsequent requested blue/magenta palette, Impeccable setup repairs and
newer frontend deployment are in the [brand palette follow-up](docs/evidence/brand-palette.md).
The 90-second application deadline sits inside the deployed backend function's
95-second limit and the browser's 95-second abort. The local Next.js proxy is
configured for 95 seconds; Vercel's separate external-rewrite platform limit is
[120 seconds](https://vercel.com/docs/limits#proxied-request-timeout).
Controlled isolated Vercel deployments verified the actual 90-second application
timeout, 95-second platform cutoff and saved-Quiz recovery, using a slow fake
provider and the unchanged application/frontend. See the [hosted timeout evidence](docs/evidence/issue-6-hosted-timeout.md).
No paid provider call or production timeout injection was used.

Repeat the **unpaid** hosted checks with both project URLs:

```bash
node scripts/demo_public_smoke.mjs https://99learn-web.vercel.app https://99learn-api.vercel.app
```

The script reads ignored root `.env` only to check that its configured secrets
are absent from public client assets and downloads; it never sends them. It
tests missing/invalid codes, the visible access failure, and saved playback at
390px/1280px with parseable exports, preserving original dates. It writes
`docs/evidence/issue-6-hosted-public.json` and screenshots. The separate
`hosted_browser_smoke.mjs` command above makes **one paid attempt** and has no
automatic retry. Chromium must be installed for either command.

After CLI authentication became available, both projects deployed successfully.
Hosted health/routing, denied codes, and a complete real generation/attempt/Result
browser journey were verified. The backend deployment reports Python 3.12 and a
95-second function timeout. The initial authentication failure and a withheld
hosted candidate are retained in [deployment smoke evidence](docs/evidence/deployment-smoke.md).
The subsequent [controlled hosted deadline check](docs/evidence/issue-6-hosted-timeout.md)
closed the expiry verification gap. Local provider-boundary tests also cover
cancellation. The real paid provider was not deliberately stalled.

Provider implementation follows [OpenRouter web search](https://openrouter.ai/docs/guides/features/plugins/web-search)
and [structured output](https://openrouter.ai/docs/guides/features/structured-outputs).
Deployment configuration follows [Vercel FastAPI](https://vercel.com/docs/frameworks/backend/fastapi),
[function duration](https://vercel.com/docs/functions/configuring-functions/duration)
and [external rewrite limits](https://vercel.com/docs/limits#proxied-request-timeout).

Issue #7’s reviewed examples and targeted quality fixes deployed on 2026-12-04.
All three saved Quiz/Result/export flows passed at 390px and 1280px, and one real
final generation completed through Result in 24.293s. The small mobile wrapping
fix and all failed iterations remain in the [final acceptance evidence](docs/evaluation/README.md).

## Local reliability follow-up

The [reliability report](docs/evidence/reliability/README.md) records the new
regressions, bounded live runs, exact current prompts and remaining limitations.
The backend changes were deployed to production on 2026-12-04 and verified through
the public frontend. Earlier evaluation artifacts
describe their original releases and are preserved as historical evidence.

## Interface redesign

The new `/` home screen introduces the product with Start Quiz and Read Rules.
`/rules` explains evidence, scoring, generation and session limits; `/quiz` contains
saved playback and guided creation. Choose General principles, Current markets or
Historical learning before entering a Topic. Historical learning reveals a required
period field; leaving it clears the period from the request. Use this Topic explicitly
applies a matching example. The backend still checks actual Topic semantics.

The Playful Swiss Modernism design keeps blue/magenta and adds cream/citron, bold
typography and crisp geometry. Home fits standard tested mobile/desktop viewports;
accessibility zoom retains natural scrolling. The frontend redesign is deployed at https://99learn-web.vercel.app.
Production verification passed at 320px, 390px and 1280px: Home/Rules/setup
navigation, period guidance, all three saved Quiz-to-Result journeys, evidence and
parseable Result exports. These checks made zero paid generation calls.
See [release evidence](docs/evidence/ui-redesign.json) and
[hosted checks](docs/evidence/ui-redesign-hosted.json).

## Durable generation prototype

Open `/quiz?generation=durable` to use a resumable background Generation request.
The normal `/quiz` path remains synchronous during evaluation. The prototype
returns a job ID immediately, shows actual research/generation/review progress,
and resumes status checks after a reload in the same tab without storing the
access code. It publishes only a fully validated Quiz or an explicit five-Question
offer; all existing quality and Source freshness checks remain in place.

Durable jobs have a **180-second overall limit**, a **75-second provider-call
limit**, and at most **five paid calls**. The Workflow SDK checkpoints completed
calls and verified Sources. Provider calls never automatically retry; an uncertain
step stops safely. Repeated submissions with the same key reuse one run, while
changed settings under that key are rejected. A new explicit request has a new key
and can spend credits again. Cancellation stops future steps; an already-running
provider operation may still consume credits.

Node 22.13 or newer is required; `.nvmrc` pins the tested version. Configure the
same random server-only `GENERATION_JOB_SECRET` (at least 32 characters) on both
Vercel projects. For local use, export it before `./scripts/dev.sh` so both
processes inherit the value. Retain the same value across local restarts. Never
use a `NEXT_PUBLIC_` variable for this secret. The backend retains the existing
OpenRouter key and demo code; the frontend never receives the provider key.

Only the tab's request/settings, job ID and expiring read capability are stored
in session storage. Private workflow checkpoints may include intermediate drafts;
public status responses contain only progress until a final validated outcome.
Run payload retention follows the Vercel plan (currently one day after completion
on Hobby); the app's read capability expires 24 hours after admission. Learner
answers remain in the browser. This does not add an account or shared Quiz history.

Run fast fixture checks with `npm --prefix frontend run test:browser`. The
controlled slow/restart/uncertain-step cases live in
`frontend/tests/browser/jobs.spec.ts` and run separately via their `RUN_*` flags.
They replace the provider boundary and make no paid calls. Production and live
verification evidence is recorded in `docs/evidence/durable-generation/`.
