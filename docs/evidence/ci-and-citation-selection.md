# CI and fresh rejection follow-up

## CI

The workflow in `.github/workflows/ci.yml` runs on pull requests to `main`,
pushes to `main`, and manual dispatch. Its three jobs cover API tests/mypy/ruff,
Score tests/TypeScript/production build, and regenerated contract drift plus
Chromium browser tests. Installs use committed locks and pinned tools/actions.
Tests require no provider credentials or paid requests. Browser artifacts are
retained for seven days. Workflows cancel superseded runs and have time limits.

The first actual run on `e2bea8c` passed all three jobs:
[GitHub Actions 47166130594](https://github.com/vincentoei/99Learn/actions/runs/47166130594).
This proves the workflow ran on GitHub, separately from local checks.

## Captured rejection

The prior review saw HTTP 422 `evidence_quote`, but did not retain its candidate.
Its exact mismatch cannot be recovered. This investigation reproduced that same
failure path with a targeted, temporary private diagnostic, without changing the
public response or accepting the rejected Quiz.

In [hosted sample 12](quote-rejection-hosted-before-12.json), generation wrote
“compared with the subject property”, while the retained Fannie Mae passage
says “compared to the subject property”. See [captured context](quote-rejection-captured-context.json).
The check correctly rejected this word substitution; it was not a whitespace bug.

[All diagnostic observations](citation-selection-diagnosis-samples.json) include
four local and twelve hosted requests: fifteen successes and this one rejection.
Requests were bounded, with no automatic retry or repair. These targeted samples
are not a reliability estimate. The temporary diagnostic was removed in the repair.

## Repair and regression

The model now selects only a retained passage ID, constrained by an enum in its
private generation schema. The server independently rejects unknown IDs and
attaches the matching Source ID and entire retained passage verbatim. Supplying
an authored quote or Source ID is a schema error. Public Quiz fields are unchanged.
No fuzzy word matching, extra provider call, retry or fallback was introduced.
Independent model review still checks answer support, ambiguity, distinctness,
easy English and Source suitability; attaching evidence is not proof of support.

`test_supported_question_uses_retained_passage_without_model_quote_copying` first
failed with HTTP 422 `evidence_quote` using the captured passage/word substitution;
it now passes with the original passage as the public quote. Other Questions and
review in this regression are synthetic. The historical returned-Questions replay
adapts only its citation envelope to the new private protocol; its review is also
synthetic, not evidence of a fresh provider review.

49 API tests, four Score tests and four browser tests pass (57 total). Python
lint/typechecks and frontend typecheck pass. Contract regeneration produces no
public contract diff. The added positive gap tests verify all three gap markers
stay separate and that model review receives the exact selected passage.

[One fresh real integration](citation-selection-live.json) succeeds in 12.749s,
with three actual calls, five Sources and positive model review. Its raw generation
contains passage IDs only; public citations equal their retained passages.

## Verification limits

Model review remains fallible and future requests can still legitimately be
withheld. These live samples do not establish a rejection rate. Actual hosted
90-second expiry has not been forced; cancellation is tested through the public
API with a shortened deadline. The browser-held answer key remains the accepted
self-study design. No external branch protection settings were changed.
