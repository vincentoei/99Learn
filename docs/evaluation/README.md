# Issue #7 evaluation and submission evidence

**Requested gaps fixed; reviewed examples deployed and verified.** Vincent’s
final personal review covers all15 Questions: eight fresh editorial annotations
plus seven unchanged Questions that already passed. Three saved examples are
publicly playable at https://99learn-web.vercel.app without credentials. Final
hosted checks passed all six example/viewport journeys and one bounded live
Quiz/Result attempt. Original failures, negative reviews and revisions remain
inspectable; acceptance evidence is complete on this branch. The GitHub issue
has not been closed or merged automatically.

This follow-up keeps the existing application and addresses the observed quality
issues with concrete prompts, one distractor-review verdict, and model settings.
No database, framework, product screen or new generation service was introduced.
The original [baseline report](baseline-report.md), [original Quizzes](original-examples/)
and [Vincent’s original 15 annotations](owner-review.md) remain inspectable.

## What changed and what was actually observed

- Generation/review instructions require plausible alternatives from the same
  category, support from the exact selected excerpt, distinct learning points,
  and named Source attribution with local scope.
- Review reports `plausible_distractors` for each Question; the existing gate
  rejects any false verdict even if the model says the overall Quiz is approved.
  One API regression was red before this field/gate and green afterward.
- The same `openai/gpt-5.4-mini` model uses medium reasoning for generation,
  review, repair and re-review; scope/research stay low. Temperature is omitted.
  Generation/repair remain capped at 6,500 tokens; review/re-review at 6,000 after
  medium-effort reviews sometimes exhausted 4,000. The five-call limit, one repair,
  90-second shared deadline, 1 MB responses and Source/date rules remain in force.

The [complete remediation record](remediation/README.md) retains the prompt-only,
explicit-verdict and medium-effort iterations. Initial output still had weak
wrong choices despite approval. A held-fixed original buyer Quiz changed from
approved to rejected under the revised reviewer; this is one observed model
judgment, not universal accuracy. The final broad buyer request was withheld
for a weak distractor. The narrower request first used old step names that did
not match freshly retrieved Unify evidence; the reviewer correctly rejected the
mapping. Correcting the request to the actual A.C.I.R.C. steps produced a Quiz.
No evidence gate was relaxed to force a success.

Vincent then personally reviewed all15 generated replacements. He found eight
weak choice sets, a non-exhaustive list treated as a requirement, a textbook host
credited as publisher, and three learning points repeated across valuation
Quizzes. [His exact annotations](remediation/owner-review.md) apply to
[archived generated versions](remediation/generated-examples/). The next change
is **eight disclosed Codex editorial revisions**, with no paid calls or broad
regeneration. The seven passed Questions are unchanged. The final two valuation
examples are edited derivatives of real generated Quizzes, not falsely labeled
as untouched provider output. Their [before/after manifest](remediation/editorial-revisions.json)
retains original metadata and names the editor. Publisher and non-exhaustive-list
instructions were clarified in the app as well; current exact prompts are
captured through the free public-API/provider-fixture path. No extra paid
generation was made for these last two clauses.

A final held-fixed medium-effort review returned incomplete output. Its initial
helper exited before saving per-call usage/latency; that capture limitation is
explicit in the retained failure. The helper now writes failures too. No missing
measurement, human pass, quality improvement or successful retry is invented.

## Fixed evaluation: live and controlled are separate

[cases.json](cases.json) defines six fixed live requests and nine controlled groups.
The fixed set was rerun at each documented iteration; [all attempts](remediation/summary.json)
are listed once without replaying historical billing. The final full fixed run
used medium generation/review reasoning with the then-4,000-token review cap:

| Case | Actual outcome | Wall time | Paid calls | Reported US$ |
| --- | --- | --- | --- | --- |
| Professional skills | success, five Questions | 41.148s | 3 | 0.04633975 |
| Buyer objections, broad | evidence_shortfall, weak distractor | 40.316s | 4 | 0.04717675 |
| Current market | evidence_shortfall, no qualifying dates | 7.207s | 2 | 0.01286500 |
| Historical Q1 2020 | incomplete_output; no Quiz | 60.735s | 4 | 0.06575725 |
| Missing geography | clarification before research | 2.607s | 1 | 0.00070200 |
| Weak/future evidence | evidence_shortfall | 7.039s | 2 | 0.01235500 |

[Actual records/settings](remediation/live-final/live-summary.json). Publication
was **1/6 requests**, not a factual-accuracy score. After the review-cap adjustment,
the [default release case](remediation/valuation-fundamentals-release.json) and
[corrected, attributable buyer case](remediation/buyer-objections-corrected.json)
were separately exercised with the delivered 6,000-token cap; these are explicit
follow-up requests, not silently substituted fixed-set results. Current-market
success was not forced. The historical incomplete output remains a real failure.

Final controlled evaluation: **24/24 cases across nine groups pass** in
[fixtures-final](remediation/fixtures-final/fixtures.json), fixing the clock where
needed and replacing only OpenRouter at the provider boundary. This covers stale,
undated/future and conflicting Sources, missing geography, insufficient evidence
and partial counts. Fixtures measure contract behavior, not live model accuracy.

## Three replacement Quizzes

| Saved ID | Real provenance | Readable / structured |
| --- | --- | --- |
| valuation-fundamentals | Explicit default release attempt, medium generation/review, review cap 6,000 | [Readable](../../backend/examples/valuation-fundamentals.md) / [JSON](../../backend/examples/valuation-fundamentals.json) |
| professional-skills | Final fixed-set success, medium generation/review, review cap 4,000 at generation time | [Readable](../../backend/examples/professional-skills.md) / [JSON](../../backend/examples/professional-skills.json) |
| buyer-objections | Corrected Unify New Jersey A.C.I.R.C. request, medium generation/review, review cap 6,000 | [Readable](../../backend/examples/buyer-objections.md) / [JSON](../../backend/examples/buyer-objections.json) |

Each starts from a separate real five-Question generation. The raw generated
versions remain archived. Eight Questions in the two current valuation examples
are disclosed editorial revisions; all passages remain original, with one
Citation selecting another already-retained RICS passage. The textbook publisher
assessment was corrected using its official title page. Original generation
timestamps/settings are retained, with a separate editorial timestamp in the
revision manifest and an explicit notice that old model approval does not approve
the edits. Two share a valuation Topic;
this is not three distinct Topics or a model benchmark. Their exact generation/review prompts are retained in each source record;
the final app additionally includes the two disclosed instruction clarifications; the professional record honestly preserves
the earlier smaller review cap. All three use the existing public saved-example
flow and require no credentials or paid provider work for playback.

## Keep evaluation populations separate

- **Automated:** 24/24 controlled cases; complete checks in
  [remediation/editorial-checks.json](remediation/editorial-checks.json): **149 API tests, four Score
  tests, 24 Chromium flows**, strict Python/TypeScript, Ruff, production build and
  stable generated contract. Tests do not establish editorial correctness.
- **Model:** the three generated, pre-editorial examples received model approval
  on **15/15 Questions**; [per-dimension counts and provenance](remediation/summary.json)
  retain their actual verdicts. The eight subsequent editorial edits have no
  new model approval. The failed broad/historical candidates are separate. A model verdict is fallible, including the new distractor flag.
- **Personal original review:** Vincent, 2026-12-04, **15/15** original Questions.
  Support:13 pass/1 fail/1 unsure; ambiguity:15 pass; distractors:2 pass/13 fail;
  repetition:14 pass/1 fail; Source suitability:11 pass/4 fail. These judgments
  apply only to [the archived originals](original-examples/).
- **Personal generated-replacement review:** Vincent, 2026-12-04, **15/15**.
  Support14pass/1fail; ambiguity14pass/1fail; distractors7pass/8fail;
  repetition15pass within each Quiz; Source14pass/1fail. Cross-Quiz duplication
  is separately noted. [Exact annotations](remediation/owner-review.md).
- **Final editorial review:** seven unchanged passed Questions retain those
  exact personal annotations; **eight changed Questions personally passed on2026-12-04** in
  [editorial-review.md](remediation/editorial-review.md). Never carry passes to
  changed Questions or label an agent/model check as personal review.

## Budget and model rationale

[Conservative reconciliation](remediation/budget-reconciliation.json) resolves the
account/project attribution gap using Vincent’s explanation that keys were
swapped with another project. Count all old-key usage at rotation (US$0.69412445)
plus the entire current-key cap (US$2.50), even though this includes some activity
from the other project. This gives a conservative ceiling **US$3.19412445** under
the recorded two-key history, below the US$10 project budget. Later old-key charges
belong to the other project per the owner; lifetime account usage is not a project
invoice. A new project key or different history requires reconciliation again.

Current-key usage after all calls: **US$1.29942383**, remaining **US$1.20057617**;
conservatively allocated observed project usage **US$1.99354828**. Cap unchanged.
[Before](remediation/budget-before.json) / [after](remediation/budget-after.json)
observations retain provider counters separately from per-call reports.
Remediation involved **28 explicit attempts / 78 paid calls**, with reported
subtotal **US$0.73975530** and one incomplete review missing per-call cost.
The cap/counter covers any charge; no zero cost is invented for that failed call.
One additional final hosted browser attempt passed in24.293s, three calls,
reportedUS$0.03208825. Combined follow-up total:29 explicit attempts/81 paid calls,
known reported subtotalUS$0.77184355, with the same one per-call cost unavailable.
The key-counter delta from the pre-remediation observation isUS$0.79408630;
theUS$0.02224275 residual is retained without inventing its per-call attribution.
Every generation stayed within five calls and90seconds. No automatic transport
retry or model fallback was added. The US$6 development / US$3 demo / US$1 reserve
figures remain planning allocations, not separate provider accounts.

The same small model is retained; higher reasoning made the final review catch
an observed weak distractor and unsupported mappings but increased latency/cost
and caused some incomplete outputs. Successful selected examples and failures
are both retained. No competing models were benchmarked, and replacement personal
findings are still needed before claiming a measured human-quality improvement.

## Setup, prompts and hosted status

Follow [root setup and reviewer walkthrough](../../README.md). Clean-checkout
locked installation, unconfigured saved endpoints and production build passed
at the initial implementation commit in [clean-checkout.json](clean-checkout.json).
Final runtime/type/API/scoring/browser/build checks are recorded separately above.
No provider credentials are required for local saved playback.

[Exact final prompts/configuration](prompts.md) contains current system/user messages and schemas. Scope/research retain real
release requests; current generation/review and repair/re-review after the last
two instruction clarifications are captured through the real API with a
synthetic provider, explicitly labeled and not billed. Earlier paid prompts
remain in every original attempt record.
[Assessment text](assessment.md) embeds the prompts themselves, not only links.
[Source hashes](source-hashes.json) identify the delivered app code. Free/paid
rerun commands and preservation rules are in [remediation](remediation/README.md).

The reviewed production demo is https://99learn-web.vercel.app, with API at
https://99learn-api.vercel.app. [Actual deployment identities/source hashes](remediation/deployment.json):
backend`dpl_Ck4Xx9nGEJ8SRtEyQVVh6wLJHeg1`; final frontend
`dpl_3vgbPtn9JurNq3kfSkwqJfYYTvHn`. The backend returns the exact reviewed records.
[Final unpaid hosted checks](remediation/hosted-reviewed.json) passed all three
examples at390px/1280px with Quiz/Result evidence, exports, retained dates, reload,
no overflow, no paid playback requests, and configured-secret scans of seven
public client assets/downloads. Missing/invalid codes were denied through both
origins. [One final paid browser attempt](remediation/hosted-live-final.json) also
completed generation→Quiz→Result in24.293s with exactly one outgoing request.
These live Questions were not added to the saved examples or labeled personally
reviewed. The current [signed-out branch check](public-access.json) separately
verifies public repository artifacts.

The first hosted pass caught a long Focus line expanding the buyer Quiz to1194px
at390px. A minimal style probe isolated an obsolete mobile nowrap rule; removing
that three-line rule restored390px. A Quiz-state browser regression was red before
and green after; [fresh24-browser/type/build checks](remediation/wrap-fix-checks.json)
and the final hosted rerun passed. The failed [before record](remediation/hosted-reviewed-before-wrap-fix.json)
and [screenshot](remediation/screenshots/buyer-overflow-before-390.png) remain.
No new UI surface or architecture was introduced.

The browser holds the answer key, including pre-submit Quiz exports. Correctness
is hidden only in the interface until submission. Session storage preserves the
same-tab attempt/reload, with no server history, accounts, cross-device continuity
or export import. Evidence is bounded search excerpts, not complete documents.
Unknown Publication dates remain unknown; current market Sources need verifiable
Publication dates and recent Reporting periods. Model review, Source assessment
and classification remain fallible. Provider access/credits can fail. Shared-code
and per-attempt controls do not enforce account-wide concurrent spending. The
configured key/code and private assessment brief remain excluded from artifacts.

## Acceptance ledger

| # | Evidence / remaining work |
| --- | --- |
| 1 fixed set and controlled failures | Six-case fixed set, all recorded iterations and 24 final controlled cases; live and fixtures separate. |
| 2 actual API/browser, settings, latency, cost, bounds | Per-attempt records and final checks; owner-attributed conservative budget ceiling US$3.19412445. Missing one review’s per-call cost explicit. |
| 3 three real five-Question examples, suitable playback | Three current examples and branch playback exist; two include eight disclosed editorial revisions personally approved by Vincent. All three hosted flows verified. Original failures preserved. |
| 4 owner review of 15 generated Questions | Original15/15 and generated-replacement15/15 complete. Seven final Questions retain passing unchanged annotations; eight editorial revisions personally passed2026-12-04. Final coverage15/15. |
| 5 separate findings, failures, improvements/reruns | Original personal counts, selected model counts and automated checks separated; every failed iteration retained; no human improvement claimed before review. |
| 6 exact prompts/config and model rationale | Complete prompts inline in assessment; actual effort/token changes, latency/cost tradeoffs and failures disclosed. |
| 7 setup, reviewer journey, hosted/public status | Clean-checkout and final checks pass; final signed-out branch and deployed examples checked. Hosted review/Quiz/Result/export evidence retained. |
| 8 build/type/API/scoring/browser and limits |149 API,4 Score,24 browser pass plus all checks; answer-key/session/excerpt/date/provider/budget limits above. |
| 9 private brief/credentials/code excluded | Final exact configured-secret scanning plus hosted asset/export scans; private brief stays local and ignored. |
| 10 honest ticket status | All required evidence and personal annotations now exist. Issue remains open pending normal branch integration; no false completion or automatic closure. |
