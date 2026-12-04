# Reviewed issue #7 remediation — deployed

Vincent completed the eight editorial re-reviews on2026-12-04; all five
dimensions passed. Seven passed Questions remain unchanged. See
[final personal review](editorial-review.md), [deployment](deployment.json),
[all six unpaid hosted journeys](hosted-reviewed.json), and
[one actual final generation/Result](hosted-live-final.json).


This follow-up addresses Vincent's recorded findings without adding a new
application layer. The original 15 Questions and annotations remain in
[original examples](../original-examples/) and [owner review](../owner-review.md).
New Quizzes require fresh personal review; old annotations do not approve changed Questions.

Changes: more concrete generation/review instructions for same-category plausible
wrong choices, exact selected-excerpt support, distinct learning points and Source
attribution; one per-Question `plausible_distractors` verdict enforced by the
existing review gate; medium reasoning for generation/review/repair/re-review,
with scope/research low. The model, five-call limit, single repair, 90-second
shared deadline, Source/date gates, routes and interface stay the same.

## Recorded iterations

1. `live/` plus `valuation-fundamentals.json`: prompt-only iteration. The
   held-fixed buyer review changed approved → rejected for its unsupported
   scenario, but fresh output still had weak distractors. This was not counted
   as a completed quality fix.
2. `live-v2/` plus `valuation-fundamentals-v2.json`: explicit distractor verdict
   with low reasoning. The public API regression proves a false verdict withholds
   a Quiz even when `approved` is true. Real model judgments still falsely
   approved some obvious wrong choices; the new field alone is not a guarantee.
3. `live-final/` plus `valuation-fundamentals-final.json`: final settings with
   medium generation/review reasoning. Actual outputs/settings/costs are retained.
   The 4,000-token review cap sometimes truncated medium-effort output. Release
   checks (`*-release.json`) use a bounded 6,000-token review cap, still inside
   the same 90-second deadline. Personal replacement review and hosted results
   are recorded separately.

`buyer-before-after-review.json`, `buyer-final-prompt-review.json`, and
`buyer-final-review.json` each make **one new paid review call**, preserving the
original candidate/excerpts/user message. Completed outputs are model judgments, not new
Quizzes or personal review. The final held-fixed attempt returned incomplete
output; its original helper exited before preserving per-call usage. That capture
limitation is explicit in its artifact, and the helper now records failures too. Historical usage is not charged again. These
measure specific observed reviewer behavior, not universal accuracy.

## Budget reconciliation

[Numeric pre-run observations](budget-before.json) include both key metadata
and account-wide credits. Vincent clarified that keys were swapped with another
project: later old-key spending belongs to that project. The conservative
[reconciliation](budget-reconciliation.json) includes all recorded old-key spend
at rotation (US$0.69412445) and the entire current-key lifetime cap (US$2.50),
including any pre-swap activity. That gives a project ceiling of **US$3.19412445**
under the recorded two-key history, below US$10. Current-key observed usage is
reported separately; lifetime account usage includes unrelated activity and is
not treated as this project's cost. No key limits or credentials were changed.
This is a conservative bound based on provider observations and owner attribution,
not an exact project invoice or a claim about unrecorded keys.

## Rerunnable commands

Run from root with locked dependencies and private root `.env`. All live commands
are paid, explicit and create new files/directories; none retries until success.

```bash
uv run --no-env-file --directory backend python ../scripts/evaluate.py --live --output ../docs/evaluation/remediation/my-live
uv run --no-env-file --directory backend python ../scripts/live_probe.py --output ../docs/evaluation/remediation/my-third-quiz.json
uv run --no-env-file --directory backend python ../scripts/review_retained.py --record ../docs/evaluation/runs/live-2026-12-04/buyer-objections.json --output ../docs/evaluation/remediation/my-review.json
```

Free validation and prompt disclosure:

```bash
uv run --no-env-file --directory backend python ../scripts/check_release.py --output docs/evaluation/remediation/checks.json
uv run --no-env-file --directory backend python ../scripts/prepare_submission.py
```

The API regression is
`tests/test_recovery.py::test_weak_distractors_are_withheld_even_when_review_approves`.
It was red before the verdict was accepted/enforced and green afterward. Fixture
responses are synthetic; their true verdicts do not measure editorial quality.

The narrower buyer request initially carried Empathise/Confirm labels from the
earlier record, but freshly retrieved Unify evidence names Acknowledge/Close.
The reviewer rejected those unsupported mappings. This was a request-context
error, not an accepted Quiz. `buyer-objections-corrected.json` uses the actual
retrieved New Jersey A.C.I.R.C. sequence instead. No evidence gate was relaxed.

## Final editorial and hosted resolution

[Vincent’s generated-replacement review](owner-review.md) found8weak choice sets,
1support/ambiguity problem and1publisher problem. [Eight disclosed Codex edits](editorial-revisions.json)
used existing passages without new paid generation;7passed Questions stayed
unchanged. His [fresh8/8 passing annotations](editorial-review.json) combine with
the7unchanged prior passes for15/15 final personal reviews. These are owner
judgments, not a model accuracy metric. Raw generated versions remain archived.

The final hosted check found and then verified a three-line mobile wrapping fix,
with a Quiz-state red/green regression and24browser/type/build checks. All three
reviewed examples now complete Quiz/Result/evidence/export at390px and1280px.
One final paid browser attempt passed24.293s/3calls/US$0.03208825 without retry.
Summary totals include that separate integration attempt; provider counter and
known call subtotal remain distinct, with the single missing per-call cost explicit.
