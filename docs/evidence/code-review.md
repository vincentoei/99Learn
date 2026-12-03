# Issue #2 implementation review

Fixed point: `71766edf13552c79228949a2bd0846d4e2229992` (updated main).
Reviewed implementation: `96d4a1e`.
Diff command: `git diff 71766edf13552c79228949a2bd0846d4e2229992...96d4a1e`.
Commit: `96d4a1e feat(quiz): add evidence-backed valuation Quiz journey`.

Two fresh-context reviewers ran independently using the code-review skill.
They made no edits or paid provider requests. Reports below are lightly cleaned.

## Standards

No substantive violations of the documented repository standards found. Commit
`96d4a1e` follows Conventional Commits. The implementation respects both ADRs:
retrieved passages support published Questions, model review is described as
fallible, and browser-held state produces a deterministic Score. Installed
Next.js guidance for client boundaries, local fonts and rewrites was checked.

Two optional baseline observations, both judgment calls:

- **Duplicated Code — frontend/app/page.tsx:45–48,119–122 at the reviewed commit.**
  Session restoration and progress counting repeat the same answer-validity
  predicate: `q.choices.some((c) => c.id === …answers[q.id])`. A small shared
  `hasSelectedChoice(question, answers)` helper would keep the definition of an
  answered Question consistent between restored attempts and submission
  eligibility. This is a modest maintenance improvement, not a current failure.
- **Primitive Obsession — backend/provider.py:14–15, backend/models.py:121–128,
  backend/main.py:104–110 at the reviewed commit.** `PipelineFailure` accepts
  `outcome: str`, while the public contract separately enumerates permitted
  outcomes. The route publishes `failure.outcome` through `JSONResponse`,
  bypassing response-model validation. Reusing a named outcome `Literal` in the
  exception and contract would prevent future misspellings from silently breaking
  the generated TypeScript contract. Existing call sites use valid values;
  this is optional hardening.

## Spec

No substantive spec violations or unasked scope creep found in
`71766ed...96d4a1e`.

- **Missing/partial requirements:** Hosted verification remains outstanding.
  Criterion 11 requires an early deployment attempt and recorded result; the
  authentication failure is documented in `deployment-smoke.md`. Hosted builds,
  routing, access-code behavior and deadlines remain explicitly unverified. This
  is an honest deployment limitation, not a demonstrated code defect.
- **Unasked scope creep:** None identified. Implementation stays within the fixed
  Topic, five easy Questions and browser-session state.
- **Implemented but wrong behavior:** None confirmed. Access authorization
  precedes provider work; research retains actual excerpts; generation receives
  deterministic validation and a separate positive review gate; incomplete
  attempts cannot submit; Results reveal selections, answers, explanations and
  dated evidence.

The retained final live artifact contains five supported Questions and three
recorded provider calls. Fixture tests and live observations are clearly
separated. Source, tests, installed Next.js guides and retained evidence were
inspected; the reviewer did not run paid requests or modify files.

Summary: Standards — zero substantive violations, two optional observations;
Spec — zero substantive violations, hosted verification remains outstanding.

## Follow-up

Both optional observations were addressed in the follow-up commit:

- `hasSelectedChoice` is shared by restored-session validation, progress and
  Question navigation labels.
- `FailureOutcome` is shared by the Pydantic public failure contract and
  `PipelineFailure`, so strict Python typechecking catches invalid outcomes.

After these changes, the API tests, Score tests, browser tests and both strict
typechecks pass. No prompts, provider settings or evidence acceptance checks
changed; the retained live result remains applicable. No additional paid call
was needed for these refactors.
