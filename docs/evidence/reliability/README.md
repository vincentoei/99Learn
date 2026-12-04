# Local generation reliability follow-up

Implemented, checked and deployed on 2026-12-04. Runtime model remains
`openai/gpt-5.4-mini`; the five-call and 90-second limits and provider cap remain.

## Confirmed defects and behavior changes

Four new public-API regression scenarios failed before implementation:
conceptual period input proceeded into historical evidence checks; incomplete
review output omitted its finish reason and reasoning usage; a ten-item draft
with five approved Questions could not offer a reduced Quiz; and quality failures
without repair capacity were described as evidence shortages.

- A period supplied on a Topic classified as timeless now requests clarification
  before research. The user must explicitly remove the period or identify dated
  market facts/rules in the Topic. A classifier error can still cause an unnecessary
  clarification; a year is never silently dropped. Historical market tests retain
  their period/source checks.
- Ten-Question generation/repair output limits rise from 6,500 to 10,000 tokens;
  ten-Question review from 6,000 to 9,000. Five-Question limits remain unchanged.
  This is headroom, not proof of optimal settings; actual completion and reasoning
  usage are retained. It increases possible per-attempt spend but not paid call count.
- A rejected ten-item candidate with at least five individually passing Questions
  can use a remaining call to independently review the first five passing items
  as a set. All per-item reasoning/quality flags, overall approval, Source-context
  validation and final Quiz contract still apply. IDs are renumbered; the original
  requested count is retained. An offer requires explicit acceptance and no extra
  provider request. No repeated subset search is performed.
- Stage-aware incomplete-output messages and allowlisted finish reasons distinguish
  length exhaustion from other incomplete finishes. Numeric reasoning-token usage
  is retained when supplied. No raw provider errors or credentials are added to
  the public API. Saved records omit absent new metadata rather than inventing it.
- A quality rejection with insufficient repair capacity returns `call_limit` with
  a validation check and failed quality flags in readable text. Failed recovery
  returns `invalid_candidate`; absent or unsuitable Source evidence remains
  `evidence_shortfall`. Scoped five-Question semantic failures still cannot fit
  two more calls in the original five-call allowance.

## Live observations

Real OpenRouter calls exercised the modified local FastAPI application. The Topic
for all three was “Property valuation fundamentals: comparable sales, location and
condition”, Easy, Singapore. These initial live observations preceded deployment.

| Request | Outcome | Elapsed | Calls | Reported USD |
| --- | --- | ---: | ---: | ---: |
| Ten Questions, period 2021 | Period clarification before research | 1.835 s | 1 | 0.000961 |
| Ten Questions, period blank | Success, ten Questions | 59.249 s | 4 | 0.062432 |
| Five Questions, period blank | Success, five Questions | 44.321 s | 4 | 0.045585 |

Total reported cost: $0.10897775. See [summary](live-summary.json),
[historical request](historical.json), [ten Questions](ten.json), and
[five Questions](five.json). These retain exact outgoing prompts/settings, provider
responses and final results. [Prompt constants](prompts.json) record this revision;
earlier evaluation/assessment prompt disclosures describe their original releases.

The ten-Question run used 4,441 completion tokens for generation (2,762 reasoning)
and 4,359 for review (3,026 reasoning). Both fit even the previous limits in this
particular run. Therefore this success does **not** establish that raising limits
caused the improvement, nor that the user's earlier incomplete response was token
exhaustion. Its original provider trace was not captured.

Both completed Quizzes passed automated structure/evidence checks and model review.
They have not received the owner's personal quality review. Agent inspection noted
possible overlap between ten-item Questions 5 and 6 about comparable similarity;
model approval is still fallible. These new live Quizzes are diagnostic artifacts,
not replacements for the personally reviewed saved examples.

## Budget and reproducibility

Checked key cap $2.50, usage $1.48841708 and remaining $1.01158292 before testing.
Ran at most three attempts, checking the counter before each and stopping at an
observed $0.35 increase or less than $0.40 remaining. This was a stopping threshold,
not a guaranteed billing ceiling. The existing provider cap stayed unchanged.
Immediate final counter usage was $1.56413458, remaining $0.93586542. The counter
increase ($0.07571750) differs from reported call cost; delayed accounting must not
be presented as an exact invoice. Prior project attribution is retained in
`docs/evaluation/remediation/budget-reconciliation.json`.

To rerun one paid case, use the existing `scripts/live_probe.py` with an explicit
request JSON and a new output path. Use the `request` field of the corresponding
artifact as the request. Check current allowance first; do not overwrite historical
artifacts or assume these recorded allowances remain current. No automatic retries.

## Verification

- 156 API tests passed; seven new cases cover conceptual clarification, incomplete
  review diagnostics, successful subset review, rejected subset review, invalid
  subset Source context, incomplete subset review, and exhausted recovery wording.
- Successful subset acceptance is additionally checked for renumbering, retained
  requested count, and zero provider calls. Existing wrong-count, freshness,
  ambiguity, difficulty, cancellation, offer-signature and saved-example checks pass.
- 4 scoring tests and 24 Chromium browser tests passed, including keyboard/mobile,
  saved examples, downloads, clarification focus and explicit offer acceptance.
- Python strict typecheck/Ruff, frontend typecheck and production build passed.
- OpenAPI/TypeScript regenerated for the optional finish-reason field.

No original failing live trace exists and no before/after success-rate comparison
is claimed. Only one observation per live case was collected to conserve budget.
The reduced-set recovery was exercised with controlled provider fixtures, not a
real-provider rejection. Provider availability, source coverage, semantic review,
latency and quality remain variable. No runtime model change occurred. Production verification is recorded below.

## Production deployment and verification

After explicit owner approval, deployed the tested backend working tree as
`dpl_23AtdkLJQ4gkQPfya5P4m9tQoUvL`, aliased to
https://99learn-api.vercel.app. The frontend deployment and runtime model/settings
were unchanged. See [deployment record](deployment.json) and
[hosted verification](hosted-verification.json).

The exact ten/easy/Singapore/2021 request was submitted through the browser at
https://99learn-web.vercel.app and returned period clarification in 3.806 seconds.
The period stayed visible as 2021. The public API exposes the new diagnostic
contract. Both origins passed health and missing-code checks; all three saved
examples matched their retained files, and a mobile saved Quiz completed through
Result with no browser errors.

The hosted request made 1 provider call and reported $0.00124425. The key had $0.83253542 remaining before it; the immediate counter was unchanged
when read afterward, so it is not an exact final billing statement. No additional
ten-question generation was repeated during deployment verification.
