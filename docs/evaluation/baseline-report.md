# Historical baseline report

Snapshot from `70b3a69`, before targeted remediation. Its status statements describe that point in time; see [current status](README.md).

# Issue #7 evaluation and submission evidence

**Status: incomplete — Vincent’s personal annotations cover 15/15 Questions,
with unresolved quality findings.** Hosted additions and aggregate final billing
also remain unverified. Do not close issue #7 or describe these Quizzes as
human-approved teaching material. Completed annotations do not mean quality approval.

This slice adds reproducible evaluation, exact prompt disclosure, assessment
text, and two additional real saved Quizzes to the existing Quiz/Result flow.
It does not change the model, prompts, evidence gates, paid-call limits or
product scope. Base: updated `main` at `a6e245be23f066cbc847c05c522ed86238502aef`.

## Fixed evaluation and actual outcomes

[cases.json](cases.json) fixes the requests and links controlled cases to the
existing public API/provider-boundary tests. Controlled fixtures substitute
only OpenRouter and fix the clock for temporal cases. They are synthetic and
are never saved as real examples. The Difficulty-context fixture uses generic
valuation content; buyer-objection coverage comes from the separate live case.

[Live run summary](runs/live-2026-12-04/live-summary.json), with full outgoing
system/user messages, provider settings, returned passages, structured candidates,
model reviews, actual API response and numeric usage in each case record:

| Request | HTTP / outcome | Wall time | Paid calls | Reported US$ | Published Questions |
| --- | --- | --- | --- | --- | --- |
| Professional skills | 200 success | 18.664s | 3 | 0.02571025 | 5 |
| Buyer objections | 200 success | 17.094s | 4 | 0.02611150 | 5 |
| Current Singapore market | 422 evidence_shortfall | 8.886s | 2 | 0.01381600 | 0 |
| Singapore Q1 2020 market | 422 evidence_shortfall | 18.305s | 4 | 0.03048700 | 0 |
| Missing geography / stamp duty | 422 clarification | 2.974s | 1 | 0.00066600 | 0 |
| Weak / future Atlantis index | 422 evidence_shortfall | 9.898s | 2 | 0.01350100 | 0 |

All six fixed requests were exercised once, without retry. Publication occurred
in **2/6 requests (10 Questions)**; this is an observation, not a factual-accuracy
score. Three shortfalls and one clarification are retained rather than counted
as generated successes. The current-market run retained search excerpts but
none passed the verified Publication-date gate. No current success was forced.
The historical candidate reached review, which rejected q4 Difficulty and q5
Difficulty/repetition. With four calls already used, repair plus re-review could
not fit the five-call cap; the entire candidate was withheld. The weak/future
request was classified as a current market and produced no qualifying passages.
Missing geography stopped after the scope call, before research.

Controlled results: **24/24 test cases in 9 groups passed** in
[fixtures.json](runs/fixtures-2026-12-04/fixtures.json), including stale/undated/future
Publication dates, stale selected passages, conflicting metric scopes, missing
geography, insufficient passages and partial-count behavior. These test expected
API behavior with controlled model responses; they do not measure live model
accuracy, search recall or real Source authority.

## Three real reviewable Quizzes

| Saved ID | Origin | Questions | Readable / structured |
| --- | --- | --- | --- |
| valuation-fundamentals | Existing successful hosted issue #4 run, 2026-12-04 03:02 UTC; one repair and re-review | 5 | [Readable](original-examples/valuation-fundamentals.md) / [JSON](original-examples/valuation-fundamentals.json) |
| professional-skills | This fixed live API evaluation, 2026-12-04; no repair | 5 | [Readable](original-examples/professional-skills.md) / [JSON](original-examples/professional-skills.json) |
| buyer-objections | This fixed live API evaluation, 2026-12-04; no repair | 5 | [Readable](original-examples/buyer-objections.md) / [JSON](original-examples/buyer-objections.json) |

The two valuation Quizzes share a Topic but are separate real generations;
this is not three distinct Topics or three model comparisons. All retain their
original Quizzes, metadata, passages and Source URLs unchanged. The current
branch makes each playable using **Saved Quiz → Play saved example**, with no
credentials or provider calls, through the same navigation, Result and exports.
The public GET endpoints validate the saved contract and identifier, fail closed
on invalid records, and do not rerun model review or refresh evidence dates.

## Automated checks, model judgments and human review

These denominators describe different populations and must not be merged:

- Controlled evaluation: 24/24 expected API behavior cases; not real Questions.
- Live publication: 2/6 requests; 10 published Questions. Four requests published none.
- Live model judgments: 3 review calls / 15 candidate Questions, including the
  withheld historical candidate. The model marked support, single answer,
  Source suitability, context and scope true for 15/15; distinct learning points
  for 14/15; Difficulty for 13/15. Two complete Quizzes were approved (10/10
  published Questions); the five-Question historical candidate was rejected.
  These are the model's statements, not independent accuracy findings.
- Personal owner review: **Vincent, 2026-12-04; 15/15 annotated Questions across
  the three saved Quizzes**, following his explicit confirmation of personal
  review and adoption of the supplied annotations. [Full notes](owner-review.md)
  and [structured annotations](owner-review.json) record support **13 pass / 1 fail /
  1 unsure**, ambiguity **15 pass**, distractors **2 pass / 13 fail**, repetition
  **14 pass / 1 fail**, Source suitability/attribution **11 pass / 4 fail**, each
  with denominator 15. These are personal judgments, not independently calibrated
  factual-accuracy measurements. Vincent reports checking the linked publisher
  pages; the implementation agent did not repeat those publisher-page checks.
- Complete delivered-change checks: **148 API tests, 4 Score tests and 24 Chromium
  flows passed**, plus strict Python/TypeScript, Ruff, production build and
  unchanged contract regeneration. [checks.json](checks.json) retains commands,
  outputs and failed setup attempts. Screenshots: [mobile entry](screenshots/saved-entry-390.png),
  [desktop entry](screenshots/saved-entry-1280.png), [buyer Result](screenshots/buyer-objections-result-390.png).

## Failures, changes and reruns

Vincent’s review found the published buyer-objections q3 unsupported for its
specific distrust scenario and q5 uncertain because its citation omits an
agent-role equivalence available elsewhere in the full guide. It found repeated
similarity content in professional-skills q3, weak distractors in 13/15, and
attribution/geographic-scope problems in four Questions. The model had approved
all ten newly published Questions; human findings expose fallible support,
repetition and Source judgments. The raw outputs remain unchanged, publicly
inspectable **evaluation samples with known issues**, not endorsed teaching
material. None of the three Quizzes passes every human dimension in full.
Quality remediation and a measured rerun remain pending; no unperformed fix or
improvement is claimed. Read the review notes before relying on saved content.

This issue made no changes to generation quality or model settings, so there is
no before/after quality claim or paid rerun. Two public saved-example API tests
failed before their endpoint/record existed and passed after implementation.
The browser selector check failed before the selector existed and passed after
implementation; initial browser launches also exposed sandbox port restrictions
and the nondefault Chromium installation path, documented as environment failures.

Earlier real development failures remain inspectable, with their own populations:
[missing excerpts / rejected settings](../evidence/issue-2.md),
[PDF line-wrap false rejection](../evidence/quote-validation-fix.md),
[paraphrase rejection / passage-selection change](../evidence/ci-and-citation-selection.md),
and [Difficulty failure, exact-draft fresh review and fresh reruns](../evidence/issue-4-follow-up.md).
The earlier Difficulty replay used one fresh paid review of a held-fixed draft;
the stricter reviewer rejected a known recall item, and a fresh ten-medium run
still failed. It demonstrates one observed rejection improvement, not universal
semantic correctness. Historical replay usage is not new spending. No fabricated
improvement or perfect metric is added here; Vincent’s actual findings above
were supplied after the initial implementation commit.

## Model choice and budget

The actual tested model is `openai/gpt-5.4-mini`, low reasoning, temperature omitted,
Exa max_results 5; schema constraints on scope/generation/review; no fallback or
transport retry. It remains configurable. In this run it produced two supported
by-model five/easy Quizzes in 17.094–18.664 seconds, each reporting US$0.0257–0.0261.
That supports retaining it as the small-budget candidate; no competing models
were benchmarked. Market shortfalls and the earlier Difficulty error limit any
quality claim. The initial reasoning setting failure and subsequent actual
configuration are retained in issue #2 evidence.

This run: **16 paid calls in six attempts, reported US$0.11029175**; maximum four
calls per attempt; all below 90 seconds. The runner allows at most six attempts,
stops before the next case once cumulative reported cost reaches US$0.30, and
stops on missing cost metadata. A single attempt can cross that soft stop; it is
not a hard dollar reservation. No live retry/repair was requested by the runner.
The application still enforces its own five-call, one-repair, 90-second allowance.

The provider key had a verified **US$2.50 lifetime cap**, remaining US$2.10495422
before and US$2.03859572 immediately after. Key usage moved US$0.39504578 →
US$0.46140428 (delta US$0.06635850), differing from call costs. Preserve both;
reporting delay/search billing means neither is a reconciled invoice.
This configured cap leaves headroom under the US$3 demo target. Targets remain
US$6 development/evaluation + US$3 demo + US$1 reserve = US$10. This run used the
already capped key; no spending controls were changed. Aggregate final billing
across retired keys and all account activity is **unverified**, so total-project
budget compliance cannot be certified from this key alone. The app does not
cap concurrent/account-wide spending. No additional paid calls are needed for
saved playback, the checklist or the checks below.

## Rerun from a clean checkout

[Clean-checkout verification](clean-checkout.json) passed locked Python/npm
installation, all three unconfigured public endpoints and a clean production
build from archived commit `d6a7710`. No credentials or existing dependencies
were copied. The only later changes are review/documentation evidence.

Follow [root setup](../../README.md#local-run). `npm ci --prefix frontend` and
`uv sync --locked --directory backend` install pinned lockfiles. For offline
saved playback, no `.env` or provider configuration is required: run the two
servers directly as in the root README. `scripts/dev.sh` expects a local `.env`.
In the entry screen select each Saved Quiz, answer all five Questions, submit,
expand evidence, open original Sources, and download Quiz/Result JSON. Never
place credentials in a request JSON, prompt, export, commit or public log.

Run the fixed **free** cases (output directory must not exist):

```bash
uv run --no-env-file --directory backend python ../scripts/evaluate.py --output ../docs/evaluation/runs/my-fixtures
```

To enable live generation privately set root `.env` with `OPENROUTER_API_KEY`,
`DEMO_ACCESS_CODE` and optional `OPENROUTER_MODEL`; use the tested model to match
this run. The runner checks an existing lifetime key cap ≤ US$2.50 and at least
US$0.50 remaining, never changes provider controls, and records numeric counters.
The following explicitly makes up to six paid attempts and creates new records:

```bash
uv run --no-env-file --directory backend python ../scripts/evaluate.py --live --output ../docs/evaluation/runs/my-live
```

Results are nondeterministic. Date gates use actual UTC time on live reruns;
current-market results will change. Do not retry until success or substitute
fixture output for live evidence. Keep every attempt, including shortfalls.
`live_probe.py` still supports one explicit request and now retains actual
outgoing prompt/schema payloads. It redacts configured secrets before writing.

Regenerate readable records and prompt disclosure without paid requests:

```bash
uv run --no-env-file --directory backend python ../scripts/prepare_submission.py
```

It captures structural repair/re-review through the real API using the existing
synthetic provider fixture. This is explicitly **not** an additional real Quiz,
live repair or model judgment. It never overwrites owner annotations. Vincent’s completed review is retained
as supplied; regeneration of documentation cannot turn failed findings into passes.
[The complete expanded prompts](prompts.md) and [assessment-field text](assessment.md)
contain the actual system and user messages themselves, with configuration and
provenance. All per-live-attempt messages are also in their original run records.

## Hosted status and limits

Existing public demo: https://99learn-web.vercel.app, API:
https://99learn-api.vercel.app. This ticket does not deploy either project.
[The fresh unpaid hosted check](hosted-public.json) records actual availability,
server code rejection, public saved playback/Result/exports at 390px/1280px and
client/export scans for configured secrets. It checks the **existing production
valuation example**, not deployment of the new selector/Quizzes. All three are
playable from this branch locally; hosted release of the two additions is pending.
No live hosted provider success is inferred from an unpaid check; the existing
[issue #6 paid browser record](../evidence/issue-6-hosted-live.json) remains separately
attributed. [Signed-out public access](public-access.json) passed **11 checks** in a fresh
anonymous Chromium context: the repository, this published branch’s README,
all three structured real examples and exact prompts are readable without login.
The same record retains actual hosted status, including 404 for the two undeployed
additions. No authenticated browser state was used.

The browser holds the answer key, including in pre-submit Quiz exports. Correctness
is hidden only in the interface until submission; this is self-study. Session
storage preserves selections/reload in the same browser tab/session, with no
accounts, cross-device history, server persistence or export import. Exports are
local records, not secure test results. Evidence consists of bounded excerpts;
full documents were not inspected. Undated professional-skill Sources remain
explicitly unknown. Current-market gates require verifiable Publication date and
recent Reporting period; retrieval time never substitutes. Model authority,
support, Difficulty and scope judgments remain fallible, and search/provider
availability and credits can fail. Paid generation stays shared-code gated,
with bounded calls/deadline and no account-wide budget guarantee. Saved playback
remains available without provider credentials or credits when the app is up.

## Acceptance-criterion ledger

| # | Evidence / actual status |
| --- | --- |
| 1 fixed set and separate controlled failures | cases.json; six real requests; 24 controlled cases. Complete. |
| 2 actual API/browser outcomes, latency, settings, budget | live-summary and per-case payloads; checks/hosted records. Per-run cost bounded; aggregate retired-key billing remains unverified. |
| 3 three real five-Question Quizzes and playable examples | Three readable/JSON records and branch playback exist. Personal review found quality issues in all three, so suitability is not fully met; remediation/rerun pending. Existing production has one; additions not deployed. No current success forced. |
| 4 personal annotations on at least 15 Questions | **Vincent, 2026-12-04, 15/15 annotated**; notes and structured records retained. Complete review coverage; quality approval not claimed. |
| 5 separate denominators, failures, changes/reruns | Sections above and original run records. Actual personal findings retained with denominators; no quality fix or rerun claimed. |
| 6 exact prompts/config and observed model rationale | prompts.md + inline assessment.md, actual per-attempt request_payload records; controlled repair clearly labeled. Complete. |
| 7 reproducible setup, reviewer journey, hosted/public status | Root setup, rerun commands, clean-checkout and anonymous access records. Hosted additions pending; status explicit. |
| 8 build/type/API/scoring/browser and honest limitations | checks.json and limitations above. Actual counts recorded there. |
| 9 private brief/credentials/demo code excluded | No original brief copied. secret-scan.json and hosted-public.json record staged/export/client checks; challenge2.md remains ignored and unstaged. |
| 10 ticket stays incomplete without real evidence/review | **Open/incomplete. Review coverage complete; known quality failures, hosted additions and aggregate billing proof remain unresolved.** |
