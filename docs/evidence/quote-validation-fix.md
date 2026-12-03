# Fix false quote rejection caused by PDF line wrapping

The user reported two hosted attempts rejected with:
“The generated Quiz failed structural or evidence checks and was withheld.”
A fresh real provider capture reproduced the same failure. The user's original
responses did not retain candidate details, so their exact failed checks cannot
be retrospectively inspected.

## Deterministic reproduction

Command:

```bash
uv run --no-env-file --directory backend python -m pytest tests/test_generation_replay.py -q
```

Before the fix: **1 failed in 0.18s**, HTTP 422 with the user's exact error.
After the fix: **1 passed in 0.16s**, HTTP 200 with five Questions.
The replay substitutes only OpenRouter's HTTP boundary. Research and generation
come from the [real captured responses](../../backend/tests/data/returned-passages.json).
The replay's positive review is synthetic; this test is not live review evidence.

The failure was also minimised to a single space replaced by a newline in a
synthetic Source passage, through the same public generation API. The provider's
Question and quote remain unchanged. LF, CRLF, tab and nonbreaking-space versions
all reproduced the false rejection before the fix and pass afterward.

## Diagnosis

Ranked hypotheses were: quotation whitespace/typography differences, wrong
Source/passage references, or invalid Question shape/identifiers. Inspection of
the captured failing response ruled out the latter two: strict schema validation,
five unique q1–q5 identifiers, distinct Question wording and every evidence
reference were valid. Questions q1 and q4 each quoted identical wording but
collapsed PDF line-wrap whitespace. Both matched only after whitespace folding.
For example, the retained text contained `as \nevidence`; the model used
`as evidence`. Literal substring comparison incorrectly rejected that formatting
difference as unsupported evidence.

## Fix and boundaries

Within each already-retained, continuous passage, matching now permits whitespace
runs to vary. Every other character remains literal: no case folding, punctuation
replacement, fuzzy words, inferred evidence, or joining of separate passages.
The returned Citation quote is replaced with the original verbatim substring
found in that passage. The retained Source/passages and stable IDs are unchanged.
Independent model review receives those verbatim Citations and must still approve
all Questions. No retry/repair loop, extra model call, or prompt change was added.

Public failures now carry an optional safe `validation_check` category identifying
schema, identifiers, wording, evidence reference/quote or review rejection. The
category contains no Question text, quotes, credentials or raw provider errors.
The OpenAPI and TypeScript contracts were regenerated together.

Regression checks cover unchanged words and punctuation, preserved word boundaries,
nonexistent references, and quote attempts spanning excerpt gaps. These continue
to be rejected. The captured failing replay succeeds without weakening those gates.

## Validation and observations

- 45 API tests passed, including the actual-provider replay and minimal whitespace cases.
- Four independent Score tests and four browser tests passed (latest browser run 9.6s).
- Python strict typecheck, TypeScript route generation/typecheck and Ruff passed.
- No temporary debug logs were added. The probe can now choose an output path and
  retain credential-free provider responses for future deterministic replays.
- Existing historical integration artifacts were preserved; diagnostic attempts
  below have separate filenames. Fixture review is distinguished from live review.

| Real local attempt | Outcome | Elapsed | Notes |
|---|---|---:|---|
| [Before 1](generation-rejection-before-1.json) | Success | 10.887s | Confirms intermittent behavior; original validator |
| [Before 2](generation-rejection-before-2.json) | Invalid candidate | 10.304s | Contains the two whitespace-only mismatches; original validator |
| [After 1](generation-rejection-after-1.json) | Success | 11.853s | Fresh provider research/generation/positive review with corrected validator |

These observations are not a reliability estimate. The exact failure was captured
and replayed deterministically; the fix is based on that cause, not on a lucky
manual retry. Hosted verification follows deployment of this commit.

## Deployed verification

Backend commit `44737241468a64a92a59601aef629fb58a97251e` is deployed to the
existing `99learn-api` production project. [Deployment verification](quote-fix-deployment.json)
records READY status, Python 3.12 and the unchanged 95-second function timeout.
Health returned 200 and missing/invalid codes returned 403 through both backend
and frontend origins. Frontend runtime code and the shared access code did not change.

Three fixed fresh hosted samples were performed after deployment, with no retry
inside any attempt and no retries-until-success sampling:

| Sample | Outcome | End-to-end request elapsed | Backend elapsed | Reported usage.cost sum (USD) | Verification |
|---|---|---:|---:|---:|---|
| [Hosted 1](quote-fix-hosted-1.json) | Success | 15.065s | 14.336s | 0.02132125 | Complete mobile browser generation/attempt/Result journey; one actual outgoing POST observed |
| [Hosted 2](quote-fix-hosted-2.json) | Success | 14.399s | 13.439s | 0.02077825 | Public hosted API; five Questions; every public quote is a literal retained-passage substring |
| [Hosted 3](quote-fix-hosted-3.json) | Success | 13.667s | 13.015s | 0.02069650 | Public hosted API; five Questions; every public quote is a literal retained-passage substring |

All three used real Exa research, structured generation and positive model review,
with three paid calls per request. The first browser response was also checked
for exact public-quote substring matches. Its [Quiz screenshot](screenshots/quote-fix-hosted-1-quiz-mobile.png)
and [Result screenshot](screenshots/quote-fix-hosted-1-result-mobile.png) were
opened for agent visual inspection. This is not human quality review.

The three hosted samples reported US$0.062796 in usage.cost. The six agent
before/after diagnostic and verification attempts for this fix together reported
US$0.12160575. The user's earlier attempts are not included because their usage
records were unavailable. These figures are available provider metadata, not
billing reconciliation or a success-rate guarantee.

The deterministic captured failure and the minimal line-wrap cases pass; changed
content and gap bridges still fail. Both independent code-review axes found no
issues in this repair. There is no temporary production debug logging to remove.
Unused provider reasoning fields were omitted from retained response subsets;
content, annotations, refusal, model and available usage remain sufficient to
replay the actual bug. The replay was rerun successfully after that minimisation.

Actual hosted 90-second deadline expiry was not deliberately induced, as before.
This fix does not change deadlines, model settings, prompts or the maximum call
count. Model review remains fallible and genuinely unsupported outputs may still
be withheld. The confirmed false rejection from PDF whitespace is fixed.

A final boundary regression checks a model quote padded with whitespace that
would become shorter than the public Citation minimum after matching. The
canonical Citation is now revalidated before review, returning evidence_quote
rather than an uncaught final-schema error. That test was red before the guard;
all 45 API tests pass afterward. This preserves existing schema constraints and
does not change valid-quote matching. The guard is commit `6d7ce78`; the earlier
three hosted records above explicitly identify the main fix at `4473724`.

The final guard deployment is READY and verified in
[final deployment metadata](quote-fix-final-deployment.json). One additional
bounded [fresh hosted request](quote-fix-hosted-final.json) against exact commit
`6d7ce78ef61db13c5eddc198a67b6fd326c50828` returned HTTP 200, five Questions,
five Sources and 14 passages in **14.650s** (backend 14.192s), with every public
quote a verbatim retained-passage substring. Its reported usage.cost is
US$0.02134225. Thus all four fresh hosted verification attempts after the core
fix succeeded, including one complete browser journey. The seven agent
before/after observations for this repair reported US$0.142948 total; this is
available usage metadata, not a billing reconciliation. The final automated
count is **53**: 45 API tests, four Score tests and four browser tests.
