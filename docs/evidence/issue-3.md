# Issue #3 acceptance evidence

Ticket: [Reject and repair unsupported Quizzes with actionable recovery](https://github.com/vincentoei/99Learn/issues/3).
Branch: `feat/issue-3-quiz-recovery`, based on updated `main` at
`0537f0265bf85cb4627287a2ca0e577d1764e1be`. Only issue #3 is implemented.
Local untracked glossary/ADRs and `challenge2.md` are excluded from the commits.

## Budget evidence correction

The supplied replacement key's non-resetting **US$2.50 cap** was verified
through OpenRouter's read-only metadata API. The user then authorized updating
the backend Production secret and redeploying. Both operations succeeded.

- **Production deployment:** `dpl_4BK96hWGPhXtBaj2qbY7vXVmKBqa`, READY.
- **Production alias:** `https://99learn-api.vercel.app`, verified on that deployment.
- **Hosted smoke check:** backend/frontend health 200; missing access code 403;
  one real generation through the frontend returned five Questions in 11.133s.
- **Paid smoke calls:** three (research, generation, review), reported total
  cost US$0.02037625. No automatic retry was made.
- **Latest key snapshot:** US$0.00567356 usage, US$2.49432644 remaining,
  US$0.50 cap headroom against the US$3 demo target. Key counters have not
  reconciled with the completed smoke-call costs; these are observations,
  not an exact final invoice.

The US$10 key snapshot is historical. The current local root `.env` also now
matches the supplied replacement key. No credential is recorded in Git.
The earlier `[SENSITIVE]` export limitation was resolved by explicitly setting
the authorized key as a Production Secret and redeploying. No human key-mapping
check is needed now. [Sanitized rotation and smoke evidence](issue-3-key-rotation.json).

This redeployed the **existing production version**, keeping the key rotation
separate from deployment of the unmerged issue #3 branch. The successful hosted
smoke does not establish hosted behavior of PR #9's repair path.

## Acceptance criteria

| # | Criterion | Evidence and limits |
| --- | --- | --- |
| 1 | Reject invalid structure, counts, choices, answers, repeated wording, references and fabricated quotations; preserve excerpt boundaries. | `test_generation.py` persistently invalid candidate cases and quote regressions reject output even after repair. `test_citation_selection.py` verifies real retained passages are attached and disconnected snippets remain separate. `test_recovery.py::test_duplicate_choices_with_different_spacing_are_rejected` adds whitespace/case normalization. Candidate schemas reject model-authored quotes/Source IDs entirely. |
| 2 | Separate fallible semantic review checks evidence, ambiguity, learning points and Difficulty; attribute advice and treat retrieved material as data. | Each review receives all retained Sources and the complete candidate. `test_rejected_ambiguous_quiz_is_repaired_and_independently_reviewed` checks retained evidence is also passed to repair. `test_repair_rejection_never_publishes_a_partial_quiz` covers every review flag. Prompts explicitly require attribution, support for explanations, one defensible answer, distinct learning points and easy recall, and treat content as data. Metadata and UI say review can miss errors. Fixtures prove gating, not real model accuracy or resistance to every prompt injection. |
| 3 | At most one repair/re-review, five paid attempts including failures, stop on success. | Successful initial candidates take three calls. Structural repair takes four; semantic repair takes five. `test_failed_paid_attempts_count_toward_the_hard_five_call_limit` proves five failed attempts consume the allowance and the sixth starts no external work. `test_exhausted_call_allowance_blocks_external_work` exercises the API failure. Refusal/provider/incomplete failures have no repair/retry/fallback. |
| 4 | Shared 90-second deadline, remaining external timeout, bounded output, controlled failure without partial success. | API tests cover initial timeout, timeout across stages, an already-expired deadline with zero paid requests, shrinking per-request timeouts, provider read timeout, and the 1 MB response bound. Output limits are 1500/6500/2200/6500/2200 tokens. Both an outer cancellation deadline and per-call remaining timeout apply; final approval also checks expiry. PR #9 repair-path hosted cancellation remains unverified. The existing production backend was separately redeployed for the authorized key rotation and passed one live generation smoke check; actual deadline expiry was not induced. |
| 5 | Shortfall preserves the request and offers Topic refinement; never pad/shorten. | No retained passages stops after research. Persistent failed semantic review returns `evidence_shortfall` after the one repair. All candidates still require exactly five Questions. The screen keeps the demo code, refinement, fixed Topic/count/Difficulty. “Refine Topic” focuses an optional narrowing field; it makes no request. Ten Questions and ten-to-five recovery remain outside this ticket. |
| 6 | Actionable failure states in the generation screen, preserved input, no expensive loops. | API fixtures distinguish access denial, provider credentials/rate limits/unavailability, exhausted credits/key/workspace budgets, refusal, incomplete output, call allowance and timeout. Raw provider errors/credentials never reach the client. Browser tests verify distinct titles/actions and retained input. Browser connection timeout also maps to timeout. The submit button is the only way to start another generation attempt. |
| 7 | Spending controls with headroom and usage against $6/$3/$1 targets. | **Verified key configuration and headroom.** The supplied non-resetting $2.50 key was explicitly set as the backend Production Secret; redeployment reached READY and one hosted generation succeeded. Latest key metadata reports $0.00567356 usage and $2.49432644 remaining, giving $0.50 cap headroom against the $3 demo target. Completed smoke-call costs total $0.02037625 and have not reconciled with key-level counters; do not treat the snapshot as an exact invoice. Historical pre-rotation usage of $0.69412445 is conservatively allocated to the $6 development target; the $1 reserve remains a planning allocation, not a verified separate account balance. The current local key also matches the replacement. [Budget snapshots](issue-3-budget.json); [rotation and smoke evidence](issue-3-key-rotation.json). |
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
no management key or authenticated dashboard was available. **Correction after user feedback:** this review used local-key evidence; it did not verify the replacement or production key. After the user supplied the replacement key, OpenRouter independently verified its $2.50 cap, $0.00406366 usage and $2.49593634 remaining allowance. This confirms demo headroom. The user subsequently authorized setting that key explicitly in Vercel Production and redeploying. This succeeded and passed a hosted generation smoke check, resolving the key-selection verification gap. Latest usage observations and billing-reporting limits appear above.

No scope creep found. Topic refinement supplies the requested shortfall
recovery; ten-Question recovery remains deferred. No additional concrete
failures found: structural validation, retained-passage citations, separate
semantic review, bounded repair/re-review, deadline/call limits, preserved
input and explicit recovery align with the spec.

Review totals: **Standards: 1 optional low-priority heuristic, 0 violations;
Spec: 1 initial verification gap, subsequently resolved by the authorized production key rotation; 0 additional defects.**
No implementation fixes were required by review. PR #9 live semantic quality,
its hosted repair-path behavior and exact phase-level billing are not established
by the controlled fixtures or the existing-version key-rotation smoke check.

Provider references: [limits and budget error metadata](https://openrouter.ai/docs/api/reference/limits)
and [management API keys](https://openrouter.ai/docs/guides/overview/auth/management-api-keys).
