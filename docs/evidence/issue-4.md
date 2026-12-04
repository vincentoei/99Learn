# Issue #4 acceptance evidence

**Latest follow-up:** [targeted live checks and the Difficulty review fix](issue-4-follow-up.md).
The initial snapshot below records the implementation at `9608858`; the follow-up
records later findings, fixes, test totals and coordinated Preview verification.

Ticket: [Support scoped property Topics, Difficulty, and market periods](https://github.com/vincentoei/99Learn/issues/4).
Branch: `feat/issue-4-scoped-topics`, created from updated `main` at
`b47cd17` on 2026-12-04. Only issue #4 is implemented. Existing untracked
`GLOSSARY.md`, `docs/adr/` and local `challenge2.md` are excluded from commits.

## Acceptance criteria

API test names below refer to [test_scoped_topics.py](../../backend/tests/test_scoped_topics.py)
unless another file is named. These use the real API/pipeline with synthetic
OpenRouter responses, not actual retrieval or a factual-quality benchmark.

| # | Criterion | Evidence and limits |
| --- | --- | --- |
| 1 | Free-text Topic, five/ten count (five default), easy/medium/hard; reject unsupported counts in API and UI. | `test_free_text_and_medium_context_survive_to_quiz`, `test_ten_complete_questions_publish_with_ten_reviews`, `test_difficulty_and_scope_reach_all_stages`, and seven unsupported-count cases, including string and boolean values. Browser selects ten/hard and verifies five is initially selected. Native selects expose only supported counts/Difficulties. |
| 2 | Offer five after a ten-Question shortfall only when five pass; acceptance publishes five; fewer than five means refinement. | `test_ten_questions_are_never_silently_shortened`, `test_partial_candidates_never_publish_or_offer_five`, and `test_five_questions_must_pass_review_before_an_offer`. Offers contain no `quiz` response; explicit acceptance verifies a signed, request-bound, ten-minute token and requires no provider call. Requested ten and accepted five are retained. Changed inputs, tampering and expiry are rejected. Structural shortfalls request Topic refinement. |
| 3 | Require explicit geography for location-dependent Topics; same-screen clarification retains input. | `test_location_requires_explicit_input_and_can_resume` covers absent, supplied and invented geography. Explicit geography and period form fields survive independently of classification. `test_explicit_fields_survive_a_classifier_omission` verifies this even when the classifier returns null/timeless. Extraction from other input is constrained to explicit input; server checks whole-word occurrence before accepting extracted geography. Current/historical contexts always require geography. Browser exercises missing geography → supplied geography → generation with Topic, ten/hard and access code retained. Classification of arbitrary Topics remains a fallible model judgment. |
| 4 | Actionable out-of-domain explanation, no repeated loops; English interface/Quiz. | `test_out_of_domain_stops_before_research` observes one classification call, no research/generation, and property examples. Generation/review prompts require English; `easy_english` remains a required review gate. No automatic retry is added. Model classification and English quality across arbitrary inputs are not established by fixtures. |
| 5 | Easy facts/principles, medium interpretation/comparison, hard supported short scenarios; no unsupported assumptions or ambiguous answers. | Prompts encode these exact distinctions. `test_difficulty_and_scope_reach_all_stages` covers all three; `test_wrong_difficulty_is_withheld_even_when_other_checks_pass` and `test_hard_questions_do_not_bypass_other_review_gates` independently reject wrong Difficulty, unsupported answers, ambiguity, mismatched context and inconsistent scopes using controlled reviews. The browser hard fixture uses short valuation scenarios. These demonstrate gating, not real-model Difficulty accuracy or human quality review. |
| 6 | Prioritize suitable authorities, retain inspectable Source/context metadata, state automation limits. | Research/review prioritize government/statistics/established research for markets and attributable industry material for skills. Required Source assessments retain publisher, authority category and suitability notes; unclassified `other` Sources fail the gate, and market Sources require government/statistics/research categories. Result displays assessments alongside URL/title/passages and dates. README and UI disclose fallible model review and partial Source inspection. The live market search returned government/statistical pages, but no live authority review ran because date eligibility failed. |
| 7 | Current markets need verifiable Publication dates within inclusive 90 days and clear Reporting periods; unknown dates produce shortfall. | Fixed-clock parameterized `test_current_market_requires_recent_publication_and_reporting_period`: Dec 4, 2026 clock, Sep 5 inclusive success, Sep 4 failure, unknown date, future publication, old/missing/future Reporting periods. Publication-date filtering occurs before generation. A real search returned five Sources without usable provider Publication dates and stopped with `evidence_shortfall`. |
| 8 | Explicit historical period retained/displayed; retrieval, publication and reporting dates distinct; undated timeless skills allowed. | `test_historical_request_uses_requested_period_with_honest_unknown_publication` retains Q1 2020 and unknown Publication date. The default undated-skills fixture succeeds. Existing `test_generation.py::test_publication_metadata_is_not_retrieval_time` covers dated/unknown/future dates. Quiz and Result share context labels, including `Historical: <requested period>`; Source details separately display Publication date, Reporting period and UTC retrieval timestamp. A live historical success was not attempted. |
| 9 | Clear market geography/segment/metric/period, no unresolved conflicts, no false freshness. | `test_conflicting_metric_scopes_are_withheld` uses median price versus price index fixtures and a rejected independent scope review. The date matrix rejects fresh publications about old periods. `test_a_recent_period_elsewhere_in_source_cannot_freshen_an_old_citation` checks the selected passages rather than unrelated text from the same Source. Market scope fields must occur in each selected passage and match requested geography/period. Semantic conflicts still require model judgment; this does not prove universal conflict detection. |
| 10 | Quiz and Result retain normalized context, Difficulty/count, historical labels and honest dates; scoring/key model unchanged. | API tests assert context/Difficulty/actual and requested counts; the scoped browser journey verifies retained Topic/geography/hard/requested ten/accepted five through Result and reload. Dynamic navigation, progress and submit gates use actual length. Existing full Quiz/Result browser flow and all four independent Score tests pass. `frontend/lib/score.ts` is unchanged. Answer keys remain browser-inspectable self-study data; offer tokens have the same trade-off. |
| 11 | API coverage for counts, clarification, domain, Difficulty, historical/current/undated Sources, metric conflicts, future dates and fixed cutoff. | 45 new public-API cases cover the listed behaviors. Existing structural, citation, replay, recovery, authorization, call-bound and deadline tests also pass. Total API suite: 122 passing tests. Historical replay preserves actual old passage/Question content but uses a synthetic new review; it is not a new live success. |
| 12 | Browser controls plus geography clarification or period outcome to Quiz/Result or honest shortfall; fixtures distinguished from live. | `scoped controls survive clarification and an explicit five-Question offer through Result` runs real Next.js → FastAPI orchestration, replacing only OpenRouter. It reaches a five-Question Result, retains context on reload and checks mobile overflow. Historical clarification additionally verifies focus moves to the requested period field after controls are re-enabled. Entire Chromium suite: 12 passing. Live retrieval findings are separately recorded below; no fixture is represented as a live result. |

## Validation

Executed on 2026-12-04:

- API: `uv run --no-env-file --directory backend python -m pytest -q` — **122 passed**.
- Strict Python: mypy on `main.py models.py provider.py pipeline.py offers.py` — **passed**; Ruff — **passed**.
- Frontend: Next.js route generation and TypeScript — **passed**; Vitest — **4 passed**.
- Chromium: `npm --prefix frontend run test:browser` — **12 passed**.
- Production Next.js build — **passed**. OpenAPI and TypeScript contracts regenerated; post-commit regeneration produced no contract drift, and the contract was regenerated again for the review fixes.

The TDD seams (public generation API and browser journey) were explicitly
confirmed by the user. Tracer tests first failed on unsupported free-text input,
silent ten-to-five shortening, missing Difficulty gating, absent date eligibility,
missing form controls, and old selected evidence made current by another passage.
Each was implemented and rerun at that seam. Existing suites were preserved and
adapted only for the expanded contract.

The sandbox blocks default cache writes and local server binding. Tests used
`UV_CACHE_DIR=/tmp/99learn-uv-cache`; browser runs used approved execution with
`PLAYWRIGHT_BROWSERS_PATH=/tmp/99learn-playwright`. Initial cache/binding/missing
browser setup failures were resolved. The new browser test initially selected
Next.js's route-announcement alert too; it now scopes its alert to `main`.

Visual inspection: desktop 1280×900 and mobile 390×844, no horizontal overflow.
Screenshots: [desktop form](screenshots/issue-4-form-desktop.png),
[mobile form](screenshots/issue-4-form-mobile.png),
[explicit offer](screenshots/issue-4-offer-mobile.png),
[scoped Result](screenshots/issue-4-result-mobile.png). The latter two are synthetic
provider fixtures. The screenshot helper could not locate Chromium, so captures
used installed Playwright Chromium directly. No physical-device, other-engine,
or screen-reader review is claimed.

## Actual live retrieval findings

Request: `Current Singapore private residential property price index`, five,
medium. Actual input and sanitized records are retained separately from fixtures.

1. [Sandboxed attempt](issue-4-live.json): **90.091 seconds**, HTTP 504, scope
   classification timed out before a provider response. No usage/cost or Source
   returned. Billing and whether the request reached the provider are unknown.
2. [Network-enabled attempt](issue-4-live-network.json): **7.530 seconds**,
   HTTP 422 `evidence_shortfall`. Scope classification and research completed,
   with **two provider calls**, five retained Sources, and total provider-reported
   cost **US$0.0128545**. All five had unknown usable Publication dates, including
   URA/data.gov.sg pages. Generation/review were not called. No date was inferred
   from model prose, URL paths, a current-looking title or retrieval timestamp.

This confirms the new scope schema, explicit search, retained evidence and honest
current-market shortfall against a real provider. It does **not** establish live
five/ten generation, all three Difficulties, historical generation, accurate
Source-authority judgments, or human-verified Question quality. Those paths have
controlled-fixture coverage only. No hosted deployment was requested or made.
Provider costs are reported observations, not exact final billing guarantees;
the existing spending cap and five-call/90-second controls were not increased.

## Review

The code-review skill ran two independent reviewers with fresh contexts after
implementation commit `e9f5175`, against
`git diff b47cd17fd78df7576c91e915e9f55c4d71a15beb...HEAD`.

### Standards

No documented-standard violations found.

- **Possible Data Clumps — judgment call:** `frontend/app/page.tsx` keeps Topic,
  count, Difficulty, geography, period and refinement as separate state variables,
  then repeats the group in request serialization and offer invalidation.
  Consider a typed settings object. This optional refactor was not made; separate
  control state remains local to the generation screen, and the suggestion is not a documented rule violation.

Separate correctness observation: clarification tried to focus geography while
its input was disabled, and used geography even for historical-period requests.
**Fixed:** API failures identify `clarification_field`; the browser focuses the
correct input only after controls are re-enabled. The existing scoped browser
flow first failed its new geography focus assertion, then passed after the fix.
An additional historical clarification flow verifies period focus.

Standards: **0 hard violations, 1 optional heuristic finding**; the separate
focus defect is fixed. The Standards reviewer independently confirmed the fix
in `7a62bba`, with no new blockers.

### Spec

- **P2 — Explicit geography and historical period could disappear during
  normalization.** The spec requires carrying geography/temporal scope through
  generation and retaining normalized Topic context. Saved context relied only
  on the classifier, so a null/timeless classification could discard explicitly
  populated fields and skip temporal gates.
  **Fixed:** explicit geography is retained directly; explicit historical periods
  set historical scope and the requested period independently. Current/latest
  phrases and correctly classified relative current periods retain the current
  Publication-date gate; explicit fixed-year periods remain historical. Two API regressions first failed, then
  passed with a deliberately omitting classifier.

No other concrete missing requirements, wrong behavior or scope creep identified.
Conservative historical string matching and current-period parsing can reject
usable evidence; these are documented honest shortfalls, not guaranteed coverage.

The follow-up Spec review caught a regression in that initial fix: multiword
current-period input such as “latest available” and “current period” had been
forced into historical scope. **Fixed:** ordinary current phrases and correctly
classified relative periods preserve current scope. Three public-API regressions
first failed, then passed, verifying that undated Sources stop after research.

Spec: **2 findings, both fixed**. The live and human-quality verification limits above
remain explicit.

The Spec reviewer independently verified `d9206c0` with five focused cases covering
both normalization findings and confirmed resolution with no remaining concrete
blocker. Final regression totals: **122 API, 12 Chromium, 4 Score**; strict Python
and TypeScript checking, Ruff, production build and generated-contract checks pass.
Review totals: Standards **0 violations, 1 optional state-grouping heuristic**;
Spec **2 findings, both fixed and rechecked**.
