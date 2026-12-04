# Current ten-Question failure diagnosis

Recovered the final encrypted workflow step for run
`wrun_41M90F5ZTH0GZC6FWWCB1042CZ` using the installed Workflow CLI's read-only
`inspect step --decrypt` command. The committed
[fixture](../../../backend/tests/data/current-ten-rejected.json) retains only the
request, provider message content/annotations and verified Sources. No credentials,
capabilities, raw workflow envelopes or provider reasoning are retained.

## Findings

The actual model review approved all ten Questions. The deterministic
`suitable_context` check rejected the candidate. `review_rejected` in the public
response did not mean the model reviewer rejected it.

- Eight Questions cite Numbers.sg. Its review assessment says `industry`, which
  the existing market gate excludes, and leaves segment, metric and Reporting
  period null. Attribution does not override those requirements.
- Two Questions cite URA. Its assessment says `government` and `3rd Quarter 2026`.
  Both cited passages lack the literal geography `Singapore`; the original
  returned URA annotations also lack it, so truncation did not remove it.
- Publication-date verification succeeded for the two retained Sources:
  Numbers.sg's page metadata says November 10; URA's page header says October 1.
  Both fall within 90 days of December 4, 2026. The source cache does not preserve
  the exclusion reasons for the other three search results.
- URA's Reporting period parses to September 30, 65 days before the request.
  This period is accepted by the parser and recency policy. Publication-date
  verification and Reporting-period validation are separate checks.
- Some generated explanations also exceeded their selected excerpts: q4 refers
  to a November 2025 distractor absent from its table passage. Model approval
  alone therefore cannot establish that the ten Questions were fully supported.

The evidence proves selection/review violated existing Source-context policy.
It does not prove that retrieval could have found ten eligible learning points,
that all excluded search results were unsuitable, or that the strict literal
geography policy should be relaxed. No such relaxation was made.

## Focused correction and verification

Previously retrieval/review merely said to prioritize/prefer authoritative market
Sources, while generation did not state the authority restriction. All three
stages now receive the same explicit market requirements matching the existing
deterministic gate: permitted authority, context in each selected passage,
common context across selected passages from a Source, and separate publication
and reporting-period freshness checks. Repair inherits the generation policy.
No extra calls, retry, schema change or architecture change was introduced.
Five-Question acceptance remains explicit.

`backend/.venv/bin/pytest backend/tests/test_current_ten_diagnosis.py -q` replays
all four real provider messages through the pipeline without network calls.
Before correction it reproduced `evidence_shortfall/source_context` and failed
because the strict requirements were absent from outgoing prompts. Afterward it
still withholds the original invalid draft and verifies that all three stages
receive those requirements. Separate assertions isolate authority/missing fields,
missing URA geography, and the valid Reporting period. This is policy-delivery
and fail-closed coverage, not proof that a model follows the new instructions.

Local checks: 212 backend tests passed; Ruff passed; Python type checks passed.
The provider's read-only usage endpoint reported US$1.92162833 used and
US$0.57837167 remaining under the unchanged US$2.50 lifetime cap.
No paid generation was performed during diagnosis or local verification.

## Authorized follow-up outcome

After explicit approval for one bounded production attempt, the exact request
was submitted once through the hosted durable endpoint. See
[live result](live-current-ten.json), [deployment](release.json), and
[unpaid production browser checks](hosted-public.json). Runtime commit `3fd582d`
was pushed and deployed to the existing API project; the frontend runtime did
not change. All three saved examples passed at both viewport sizes.

The live run made four paid calls and finished in 82.782 pipeline seconds
(84.944 seconds observed by the HTTP probe). Outcome:
`call_limit / review_rejected / insufficient_questions`. It did not time out.
The remaining fifth call could not cover both repair and independent review.
No Quiz or five-Question offer was published, and no retry was made.

The recovered follow-up [fixture](../../../backend/tests/data/current-ten-follow-up-rejected.json)
shows that generation still selected eight Questions from Numbers.sg despite
the explicit authority restriction. Review now marked those Sources unsuitable,
but also rejected three Questions as interpretation rather than Easy recall and
one distractor (`1,540%`) as implausible. Only q4 passed all model checks. This
establishes that prompt alignment alone did not correct generation's selection.
The model also assessed an uncited news Source; its inclusion is not evidence of
support for any Question. Model assertions about URA geography are not a
substitute for the deterministic passage check.

The follow-up fixture is also replayed through the real pipeline with mocked
transport. It remains withheld after exactly four calls. No validation gates,
paid-call limits, automatic retry policy or fallback acceptance were relaxed.

Settled usage increased by US$0.07191550, matching the sum of all four call
records. The immediate key lookup lagged and omitted the final review charge;
both immediate and reconciled values are retained. The unchanged US$2.50 cap
now has US$0.50645617 remaining. This authorization is consumed.

**Exact ten-Question outcome: still unsuccessful.** The deployed policy-delivery
correction is verified, but the user's generation failure is not fully fixed.
The live result demonstrates that instruction alignment alone is insufficient;
claiming success or relaxing the evidence gate would be unsupported. No further
paid attempt is authorized.
