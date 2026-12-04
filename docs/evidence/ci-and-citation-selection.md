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
The repair code at `0c2ec67` also passed all three jobs in
[run 47171365875](https://github.com/vincentoei/99Learn/actions/runs/47171365875),
including the production build and regenerated contract check. This proves the
workflow ran on GitHub, separately from local checks.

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

## Hosted verification and review

The backend repair at `0c2ec67` was deployed to the existing `99learn-api` project
as `dpl_H4KfLkKKJ9HWnUP3mA2RMZKjeTUz`. Later test/document changes do not alter its
runtime code. The stable frontend continues to proxy to this backend; its public
contract and interface did not change.

[One hosted browser request](citation-selection-hosted-browser.json) succeeded
in 14.050s with three completed calls and positive model review. The Learner
completed five Questions, submitted, saw a deterministic 2/5 Result, and expanded
Source evidence. Incomplete submission was blocked and correctness stayed hidden
before submission. Seven public client assets contained neither configured secret;
the code was absent from sessionStorage. Mobile screenshots were inspected:
[Quiz](screenshots/citation-selection-hosted-browser-quiz-mobile.png) and
[Result](screenshots/citation-selection-hosted-browser-result-mobile.png).

[Deployment checks](citation-selection-deployment-checks.json) verify health 200
and missing/invalid-code 403 on both stable origins, all ten public Citations
across the local and hosted successes equal their retained passages, and deployment
metadata reports Python 3.12 with maxDuration 95 seconds. The diagnostic logging
is absent from the deployed repair.

### Standards

No documented-standard violations or blocking findings. An optional test setup
duplication noted by review was removed by reusing the existing generation helper;
all 49 API tests still pass.

### Spec

No findings against issue #2 or the request to create CI and investigate the
rejection. Genuine evidence, independent review and bounded calls remain required.

## Verification limits

Model review remains fallible and future requests can still legitimately be
withheld. These live samples do not establish a rejection rate. Actual hosted
90-second expiry has not been forced; cancellation is tested through the public
API with a shortened deadline. The browser-held answer key remains the accepted
self-study design. No external branch protection settings were changed.

No human check needed for this change.
