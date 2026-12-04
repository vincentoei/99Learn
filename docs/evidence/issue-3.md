# Issue #3 acceptance evidence

Ticket: [Reject and repair unsupported Quizzes with actionable recovery](https://github.com/vincentoei/99Learn/issues/3).
Branch: `feat/issue-3-quiz-recovery`, based on updated `main` at
`0537f0265bf85cb4627287a2ca0e577d1764e1be`. Only issue #3 is implemented.
Local untracked glossary/ADRs and `challenge2.md` are excluded from the commits.

## Budget evidence correction

The user subsequently supplied the replacement key and authorized its use.
A fresh read-only OpenRouter metadata request independently verified:

- **Lifetime cap:** US$2.50 (`limit_reset: null`).
- **Reported usage:** US$0.00406366.
- **Remaining key allowance:** US$2.49593634.
- **Headroom against the US$3 demo target:** US$0.50.

This replacement key differs from the one in local root `.env`. The earlier
US$10 cap and US$0.69412445 usage belong only to that local key. The earlier
conclusion that production needed its cap lowered was too broad and is
withdrawn. Retain the replacement key's smaller cap. The new observation made
no paid model request and exposed no credential in the recorded evidence.
The supplied replacement key's cap/usage are now verified; selection by the
currently deployed production function remains unverified.

With the user's explicit permission, an authenticated `vercel env pull` for
`99learn-api` production was attempted. Vercel reported three Secret values
could not be pulled and supplied `[SENSITIVE]` placeholders. `vercel env ls`
confirmed the production `OPENROUTER_API_KEY` setting exists with type Secret.
Its value was unavailable, so comparison with the subsequently supplied
replacement key was not possible. The replacement key could be queried
directly after the user supplied it; that does not establish deployed selection. The temporary export
was deleted. No production setting, deployment or spending cap was changed;
no paid model request was made. This attempt establishes the presence of a
protected setting, not which key a deployed function currently uses.

## Acceptance criteria

| # | Criterion | Evidence and limits |
| --- | --- | --- |
| 1 | Reject invalid structure, counts, choices, answers, repeated wording, references and fabricated quotations; preserve excerpt boundaries. | `test_generation.py` persistently invalid candidate cases and quote regressions reject output even after repair. `test_citation_selection.py` verifies real retained passages are attached and disconnected snippets remain separate. `test_recovery.py::test_duplicate_choices_with_different_spacing_are_rejected` adds whitespace/case normalization. Candidate schemas reject model-authored quotes/Source IDs entirely. |
| 2 | Separate fallible semantic review checks evidence, ambiguity, learning points and Difficulty; attribute advice and treat retrieved material as data. | Each review receives all retained Sources and the complete candidate. `test_rejected_ambiguous_quiz_is_repaired_and_independently_reviewed` checks retained evidence is also passed to repair. `test_repair_rejection_never_publishes_a_partial_quiz` covers every review flag. Prompts explicitly require attribution, support for explanations, one defensible answer, distinct learning points and easy recall, and treat content as data. Metadata and UI say review can miss errors. Fixtures prove gating, not real model accuracy or resistance to every prompt injection. |
| 3 | At most one repair/re-review, five paid attempts including failures, stop on success. | Successful initial candidates take three calls. Structural repair takes four; semantic repair takes five. `test_failed_paid_attempts_count_toward_the_hard_five_call_limit` proves five failed attempts consume the allowance and the sixth starts no external work. `test_exhausted_call_allowance_blocks_external_work` exercises the API failure. Refusal/provider/incomplete failures have no repair/retry/fallback. |
| 4 | Shared 90-second deadline, remaining external timeout, bounded output, controlled failure without partial success. | API tests cover initial timeout, timeout across stages, an already-expired deadline with zero paid requests, shrinking per-request timeouts, provider read timeout, and the 1 MB response bound. Output limits are 1500/6500/2200/6500/2200 tokens. Both an outer cancellation deadline and per-call remaining timeout apply; final approval also checks expiry. Hosted cancellation/billing behavior remains unverified because no deployment or paid probe was requested for this ticket. |
| 5 | Shortfall preserves the request and offers Topic refinement; never pad/shorten. | No retained passages stops after research. Persistent failed semantic review returns `evidence_shortfall` after the one repair. All candidates still require exactly five Questions. The screen keeps the demo code, refinement, fixed Topic/count/Difficulty. “Refine Topic” focuses an optional narrowing field; it makes no request. Ten Questions and ten-to-five recovery remain outside this ticket. |
| 6 | Actionable failure states in the generation screen, preserved input, no expensive loops. | API fixtures distinguish access denial, provider credentials/rate limits/unavailability, exhausted credits/key/workspace budgets, refusal, incomplete output, call allowance and timeout. Raw provider errors/credentials never reach the client. Browser tests verify distinct titles/actions and retained input. Browser connection timeout also maps to timeout. The submit button is the only way to start another generation attempt. |
| 7 | Spending controls with headroom and usage against $6/$3/$1 targets. | **Supplied replacement key cap and usage verified; deployed selection unverified.** OpenRouter reports a non-resetting $2.50 cap, $0.00406366 usage and $2.49593634 remaining. This provides $0.50 headroom against the $3 demo target. The supplied key differs from local root `.env`; its historical $10 cap and $0.69412445 usage remain separate. Conservatively attributing historical local usage to development leaves $5.30587555 to its $6 target, or $4.80587555 to its $5.50 stop threshold. Replacement-key usage leaves $2.99593634 to the $3 demo target; its smaller key cap limits further spending to the reported $2.49593634 allowance. The $1 reserve is a planning allocation, not a verified separate balance. An authorized Vercel production export returned only `[SENSITIVE]`, so active deployed key selection remains unverified. Sanitized observations: [issue-3-budget.json](issue-3-budget.json). No paid model calls were made for verification; figures are not exact billing guarantees. |
| 8 | Controlled API fixtures cover invalid/ambiguous/fabricated output, review, repair, provider states, limits, early success and deadlines. | All simulated failures use `httpx.MockTransport` at the provider boundary with the real API/pipeline. The complete API suite passes **77 tests**. No simulated failure reaches a paid provider. Existing live-response replay tests also remain passing. |
| 9 | Browser shortfall/recovery plus the valid Quiz journey, preserving settings. | Chromium's real Next.js → FastAPI → controlled-provider flow proves a shortfall, retained code/refinement/Topic/five/easy, zero requests while editing, and one explicitly submitted successful recovery. Existing complete valid Quiz → Result/evidence/reload coverage remains. Five browser-response fixtures additionally exercise credits/refusal/incomplete/timeout/call-limit display. Mobile screenshot: [issue-3-shortfall-mobile.png](screenshots/issue-3-shortfall-mobile.png). Physical-device and other browser-engine checks were not performed. |

## Validation

Run on 2026-12-04, with the pinned local Node 20.20.2 dependencies:

- API: `backend/.venv/bin/python -m pytest -c backend/pyproject.toml backend/tests -q` — **77 passed**.
- Python: strict mypy on `main.py`, `models.py`, `provider.py`, `pipeline.py` — **passed**; Ruff — **passed**.
- Frontend: Vitest — **4 passed**; Next.js route generation and TypeScript — **passed**.
- Production Next.js build — **passed** (outside sandbox process restrictions).
- Chromium browser suite — **10 passed**, including the existing valid Quiz/Result journey and explicit shortfall recovery.
- OpenAPI and frontend types regenerated using the existing contract scripts.
  Regeneration after commit produced no diff in either contract file.

The sandbox blocks local server binding and writes to the default uv/Playwright
caches. Browser checks therefore use approved execution outside those restrictions,
`UV_CACHE_DIR=/tmp/99learn-uv-cache`, `UV_NO_SYNC=1`, and
`PLAYWRIGHT_BROWSERS_PATH=/tmp/99learn-playwright`. The initial browser attempts
could not start until Chromium was installed there. The initial production build
could not parse its TypeScript subprocess output under sandbox restrictions and
was rerun outside those restrictions. These setup failures are not passing checks.

## Review and remaining verification

The code-review skill ran two independent reviewers after implementation commit
`1d1d281`, against `git diff 0537f0265bf85cb4627287a2ca0e577d1764e1be...HEAD`.

### Standards

No documented standards violations found. The commit follows Conventional
Commits; the diff respects local-file restrictions, glossary terminology, the
browser-state ADR, retained-evidence ADR and interface requirements.

One optional baseline smell: **Duplicated Code — heuristic judgment, low
priority.** `backend/tests/test_recovery.py` repeats provider-stage detection
(`"plugins" not in body` and the response schema name) and message JSON
decode/edit/encode operations. A small fixture helper could centralize those
operations while keeping each fault mutation explicit. This is a maintainability
suggestion, not a documented rule violation or release blocker. No refactor was
made: explicit boundary mutations keep each regression's fault visible, and the
same fixture convention already exists in the preceding ticket's tests.

### Spec

At review time, one partial requirement was reported: “Configure provider spending controls with headroom
and record available usage against US$6 development/evaluation, US$3 demo,
US$1 reserve targets.” The recorded key cap remains $10; the proposed $9 cap
and earlier stop thresholds are recommendations. The current control permits
spending the reserve. This is disclosed as external work outstanding because
no management key or authenticated dashboard was available. **Correction after user feedback:** this review used local-key evidence; it did not verify the replacement or production key. After the user supplied the replacement key, OpenRouter independently verified its $2.50 cap, $0.00406366 usage and $2.49593634 remaining allowance. This confirms demo headroom. The remaining check is deployed key selection, rather than replacement-key cap or usage.

No scope creep found. Topic refinement supplies the requested shortfall
recovery; ten-Question recovery remains deferred. No additional concrete
failures found: structural validation, retained-passage citations, separate
semantic review, bounded repair/re-review, deadline/call limits, preserved
input and explicit recovery align with the spec.

Review totals: **Standards: 1 optional low-priority heuristic, 0 violations;
Spec: 1 partial acceptance item (deployed key selection; corrected scope above), 0 additional defects.**
No implementation fixes were required by review. Live semantic quality,
hosted runtime behavior and exact phase-level billing are not established
by the controlled fixtures.

Provider references: [limits and budget error metadata](https://openrouter.ai/docs/api/reference/limits)
and [management API keys](https://openrouter.ai/docs/guides/overview/auth/management-api-keys).
