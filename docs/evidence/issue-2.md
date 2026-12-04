# Issue #2 acceptance evidence

Ticket: [Generate and complete one real evidence-backed Quiz](https://github.com/vincentoei/99Learn/issues/2).
Started from fetched, fast-forwarded `main` at `71766ed`, branch
`feat/issue-2-evidence-backed-quiz`. Measurements are from 2026-12-03 UTC; the latest CI and citation-selection
follow-up is linked below.

## Acceptance criteria

| # | Criterion | Evidence and verification limits |
|---|---|---|
| 1 | Reproducible stack and startup | `frontend/package-lock.json`, `backend/uv.lock`, exact direct versions, `.nvmrc`, `backend/.python-version`, credential-free `.env.example`, `scripts/dev.sh` and README commands. Next.js production build and both typechecks pass. Actual combined local startup is checked through the same-origin health route. |
| 2 | Request the default five-Question easy Quiz; truthful loading/actionable failure | `frontend/app/page.tsx` requests `{}` from the public API. `test_default_quiz_retains_evidence_and_requires_positive_review` and the generated-Quiz browser journey pass. Browser checks cover elapsed loading, a provider failure and invalid access code with inputs retained. Only the representative valuation Topic is supported in this ticket. |
| 3 | Server checks access code before paid work; secrets stay server-side | FastAPI dependency validates with constant-time comparison. Tests cover missing, invalid and missing configured code; provider boundary asserts zero requests. Root `.env` is ignored; code is not stored in sessionStorage, API records or frontend configuration. Exact configured secret values are checked against public artifacts and the production client output before commit. |
| 4 | Configurable model; one explicitly Exa research call; real excerpts and honest metadata | Final [real run](live-probe.json): `openai/gpt-5.4-mini`, OpenAI provider, five Sources, 18 separate passages. Research plugin pins `engine: exa`, `max_results: 5`. Only `url_citation.content` is retained; model prose is ignored. Content-derived IDs, Source URLs/titles and UTC retrieval timestamps are retained. All live Publication dates are unknown. Missing excerpts return shortfall; fixtures verify date retention and future/invalid dates stay unknown. |
| 5 | Structured generation and independent positive review; invalid candidates withheld | Strict Pydantic/OpenRouter schemas enforce five Questions, four distinct A–D choices, valid answer IDs, explanations and citations. API checks selected passage references, unique IDs and wording, then attaches each exact retained passage and its Source server-side. Model-authored quote/Source fields are forbidden. Five individual review decisions plus approval must all pass. Fixtures cover fabricated quotes, bad references, duplicate choices/Questions, invalid answer IDs, four-Question output, rejected/missing/failed/coerced review, refusal and incomplete output. Final live run passed all checks. One earlier live candidate was withheld; its output was not exposed to the Learner. Semantic support and source suitability remain fallible model judgments. |
| 6 | One Question; preserved navigation; progress; no incomplete submit; correctness hidden | The generated-Quiz browser test traverses Next.js → FastAPI → fixture OpenRouter, checks disabled incomplete submission, keyboard selection, backward navigation, progress and preserved answers after reload. It asserts no correct-answer or evidence UI before submission. The browser intentionally receives the answer key for self-study. |
| 7 | TypeScript equal-weight Score and complete evidence-bearing Results; session only | Four Score tests use literal expectations: 5/5=100%, 0/5=0%, 3/5=60%, incomplete throws. No timing input exists. Browser checks the 3/5 Result, all selections/correct answers, explanations, expanded passage, Source link, unknown Publication date, separate retrieval time and Result restoration. State uses tab sessionStorage; no database. |
| 8 | Bounded pipeline, deadline/output limits, actual settings/usage | Maximum three paid calls; no repair/retry/fallback loop. `asyncio.timeout` spans the pipeline with 90 seconds maximum. Provider output caps: 1 MB per response; 1,500/6,500/2,200 output tokens; retained context 1,600 characters per span, 16,000 total. API test cancels a delayed boundary under a shortened test deadline. Metadata contains actual model/provider and numeric usage/cost when returned. Final live elapsed time: 13.045 seconds. Local rewrite timeout is 95 seconds. Deployed Python function timeout is verified at 95s; actual hosted 90s expiry was not induced (see deployment smoke). |
| 9 | Public API fixture tests, denied codes, valid/evidence-free output, independent scoring and browser journey | **49 API tests**, **4 TypeScript Score tests**, **4 browser tests** pass. API tests substitute only the external HTTP transport. Browser generation/attempt/Result journey uses the full application and fixture provider; the loading/failure test separately stubs the browser response. These fixture passes are distinct from the live runs below. |
| 10 | Early bounded real integration; retain actual result/failure, excerpts, latency and usage | The first real request and corrected success ran before extended UI implementation. All four actual attempts are retained below, including failure and rejected candidate. Final supported path succeeds with explicitly selected Exa and structured generation/review. Initial model/settings failure was corrected, not hidden. No repeated automatic generation or repair was introduced. |
| 11 | Attempt early Vercel frontend/backend smoke; record result; local reproducibility | [Deployment smoke](deployment-smoke.md) retains the initial missing-credentials failure and the subsequent authenticated deployment. Both projects are now live; backend/frontend health and rejected codes pass. A real hosted browser generation/attempt/Result journey succeeds in 13.022s. Deployed function timeout is 95s. **Not induced:** actual hosted 90s expiry; cancellation is fixture-tested. No deployment protection change was needed. |

## Real integration attempts

These are sequential development observations, not a benchmark or a reliability
estimate. Each manual attempt used one bounded application request; no attempt
contained an automatic retry.

| Attempt | Artifact | Outcome | Calls | Elapsed | Reported usage.cost sum (USD) | Evidence availability |
|---|---|---|---:|---:|---:|---|
| Initial | [initial failure](live-probe-initial-failure.json) | Research HTTP 404 while temperature was set (cause inferred from catalog) | 1 | 0.459s | Unknown; no usage returned | No excerpts |
| Corrected, before UI | [early success](live-probe-before-gap-split.json) | Five Questions, deterministic checks and positive review | 3 | 15.863s | 0.01934050 | Five Sources; disjoint-marker variant subsequently discovered |
| After gap splitting | [withheld candidate](live-probe-rejected-candidate.json) | Candidate failed deterministic validation; no Quiz published | 2 | 11.295s | 0.01750075 | Five Sources, 16 separate passages; candidate was not captured, so the exact failed check is unverified |
| Final | [final live result](live-probe.json) | Five Questions, deterministic checks and positive review | 3 | 13.045s | 0.02160550 | Five Sources, 18 separate passages; generated candidate and review retained |

Available reported costs sum to **US$0.05844675**. The initial failed call's charge
is unknown. These are provider-reported usage values, not a billing reconciliation.
The [free model catalog check](model-availability.json) confirmed the model and
supported settings; temperature is now omitted. The initial probe also had a
response-decoding issue in its recorder, so the retained HTTP 404 is more specific
than the public error message. That recorder issue was corrected before the
second attempt.

Final Sources include professional/educational material from Fannie Mae,
California Department of Real Estate, RICS and McKissock. The earlier run also
returned Appraisal Institute material.
Date availability and Source suitability are not guaranteed on future retrievals.
The interface labels excerpts and unknown dates honestly. Automated checks,
model review and agent visual inspection are separate; no human review is claimed.

## Validation

- `uv run --no-env-file --directory backend python -m pytest`: 45 passed after the PDF-whitespace regression fix and canonical-length guard.
- `uv run --no-env-file --directory backend mypy main.py models.py provider.py pipeline.py`: clean.
- `uv run --no-env-file --directory backend ruff check .`: clean.
- `npm --prefix frontend test`: 4 passed.
- `npm --prefix frontend run typecheck`: clean.
- `npm --prefix frontend run test:browser`: 4 passed in 7.3s on Chromium.
- `npm --prefix frontend run build`: optimized production build passes.
- `npm audit --prefix frontend --omit=dev`: zero production advisories reported at check time.

The first production build and localhost browser launch hit sandbox subprocess /
binding restrictions; equivalent commands passed with those restrictions lifted.
Two initial failure-state browser assertions matched Next.js's own route-announcer
alert as well as the application alert. Scoping the assertions to main content
fixed the selectors; all four then passed. No application failure was hidden.

Visual inspection: actual mobile Quiz/Result screenshots were opened and checked
for wrapping, control size, focus visibility, evidence legibility and horizontal
overflow at 390px. The browser journey also uses reduced motion and keyboard
selection. This is proportionate inspection, not a comprehensive accessibility audit.

Combined startup smoke: `./scripts/dev.sh` started both applications. Through
Next.js, `GET /api/health` returned HTTP 200 with status ok and
`POST /api/quizzes` without a code returned HTTP 403 access_denied. No paid
request was made by this smoke check.

Screenshots: [generation desktop](screenshots/generation-desktop.png),
[fixture Quiz mobile](screenshots/fixture-quiz-mobile.png),
[fixture Result mobile](screenshots/fixture-results-mobile.png),
[access failure desktop](screenshots/access-failure-desktop.png),
[real Result replay desktop](screenshots/live-result-replay-desktop.png).
The real Result screenshot replayed the retained live API response in the browser
with zero paid calls; it is not an additional live provider request. All five
Questions rendered, and the desktop replay had no horizontal overflow. The
Impeccable screenshot command also captured the generation screen at desktop and
mobile sizes using the installed Chromium executable; both were visually checked.

Secret check: exact configured key/code values and provider-key patterns were
absent from staged public files and all 21 production client assets. `.env` and
`challenge2.md` were excluded from staging. Existing untracked domain docs remain
untouched.

[Two-axis code review](code-review.md) found no substantive standards or spec
violations. Two optional consistency improvements were applied: a shared answered
Question predicate and a shared typed failure outcome. The 36 API tests, four
Score tests, four browser tests (latest run 6.6s), both typechecks and contract
regeneration passed after those changes. Provider prompts/settings and evidence
gates did not change, so no additional paid request was made for the refactors.

## Authenticated hosted follow-up

The earlier Vercel credential blocker is resolved. The live app is
[99Learn](https://99learn-web.vercel.app). [Deployment evidence](deployment-smoke.md)
records remote builds, same-origin routing and access checks, the actual deployed
95-second Python function timeout, one withheld candidate and a second successful
real browser attempt. The successful request took 13.022s end-to-end (12.137s
backend), returned five Questions / five Sources / 14 passages, and reported
US$0.020905. Both hosted attempts together reported US$0.038012; the six local
and hosted development attempts recorded at that point total US$0.09645875 in available usage.cost
values, plus the initial HTTP 404's unknown charge. These are observations,
not a reliability estimate or billing reconciliation.

The public application source did not change for hosting. Upload exclusions and
a one-request browser smoke script were added; no fixtures/test provider were
deployed. Manual human review of the live Questions remains the user's next step.

## PDF line-wrapping rejection fix

The user subsequently reported two rejected hosted attempts. A captured real
provider response reproduced the identical HTTP 422 message in a deterministic
public-API replay. Two supported quotes differed from their retained PDF
passages only by line-wrapping whitespace. The validator now locates the same
content with whitespace-only flexibility inside a single passage and returns
the original verbatim substring. It still rejects changed words, punctuation,
missing word separators, fabricated references and excerpt-gap bridges.

[Bug diagnosis, regression and live verification](quote-validation-fix.md)
records the reproduction and fix separately from the earlier historical runs.
There are now 45 API tests, plus the existing four Score and four browser tests.
The shared public failure contract includes a safe `validation_check` category
so future genuine rejections can be distinguished without exposing content or
credentials. No retry/repair loop or extra call was added.

The PDF-whitespace repair is deployed as backend source `4473724`. Three fixed
fresh hosted attempts after that deployment all succeeded (15.065s, 14.399s,
13.667s); one completed the entire browser journey. Public quotes were verified
against the original retained passages. [Repair evidence](quote-validation-fix.md)
records the captured regression, 53 passing automated tests, independent review,
exact deployment metadata and the remaining hosted timeout-expiry limitation.

Final Citation-boundary guard `6d7ce78` is deployed and its additional fresh
hosted request succeeded in 14.650s. Across the core fix and guard, all four fresh
hosted verification attempts succeeded. The final count is 45 API + four Score +
four browser tests (53), with literal public quotes verified in every hosted result.

## CI and subsequent paraphrase rejection

[Latest CI, diagnosis, regression and deployed verification](ci-and-citation-selection.md).
The fresh captured rejection was correct: the model changed “compared to” to
“compared with”. Generation now selects retained passage IDs and the server
attaches exact evidence, preserving the independent review requirement. Historical
measurements above describe their original revisions.
