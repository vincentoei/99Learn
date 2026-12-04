# Issue #5 — Play saved examples and export Quiz Results

Implemented on `feat/issue-5-saved-examples`, starting from freshly fetched
`origin/main` at `bfdf724ffbb2e2d323298ea3b349f44ade5ccc95` on 2026-12-04.
Scope: one saved real generated Quiz, public playback in the existing journey,
inspectable downloads, validation, browser coverage and continuity documentation.
No deployment, paid generation, account or shared-link feature was added.

## Acceptance evidence

| Criterion | Evidence |
| --- | --- |
| Retain at least one genuinely generated Quiz as structured data and readable text, with Topic, settings, generation time, Sources/passages and date/period context; distinguish fixtures. | [JSON](../../backend/examples/valuation-fundamentals.json) and [readable text](../../backend/examples/valuation-fundamentals.md) preserve the exact Quiz from scenario 3, attempt 1 of the [existing real hosted record](issue-4-hosted-after-review-fix.json). Generated **2026-12-04T03:02:29.903862Z**, five/easy valuation fundamentals, timeless skills, `openai/gpt-5.4-mini`, low reasoning, Exa, original five call records including repair/re-review and original usage/settings. Five Sources and ten retained passages; unknown Publication dates and absent periods remain unknown. The public API test compares the entire Quiz with that independent original record. Synthetic generated-journey fixtures remain labelled as synthetic. |
| Public saved-example entry loads the established contract, clearly labels saved content and preserves historical context. | Home screen **Play saved example** calls unauthenticated `GET /api/examples/valuation-fundamentals`. `SavedExample.quiz` uses the existing `Quiz` model and generated TypeScript contract. Session origin survives reload; the saved notice displays the original generation time and explicitly says evidence is not refreshed/current. Saved market contexts use “at generation” rather than “current”. [Mobile entry](screenshots/issue-5-entry-mobile.png), [desktop entry](screenshots/issue-5-entry-desktop.png). |
| Complete the example and inspect Score, answers, explanations and Evidence without code/provider work, including live failure/exhaustion. | Two full browser journeys: mobile without entering credentials, desktop after a simulated `credits_exhausted` response. Both retain navigation/selections across reload, submit a known **4/5 (80%)** attempt, inspect original explanation, Source link and verbatim passage, and retain the submitted Result on reload. They observe **zero generation requests during saved playback**. API provider-boundary tests assert **zero OpenRouter calls**, both without configured credentials and with an exhausted-provider transport that would return 402 if reached. [Mobile Result](screenshots/issue-5-result-mobile.png), [desktop Result](screenshots/issue-5-result-desktop.png). |
| Download current Quiz and submitted Result as structured data with selections, Score, explanations, Sources/evidence; exclude secrets. | **Download Quiz JSON** works during a Quiz and on Result. **Download Result JSON** appears after submission. Browser downloads are read from disk and parsed: full `quiz` equality with the original response, saved/generated origin, exact selections, independent expected Score, submission time and stable Result export after reload. Explanations, Sources and evidence are inside the unchanged Quiz. Existing synthetic generated flow also downloads its Result and verifies a known **3/5 (60%)** attempt. Tests check absence of configured test code/key/header names. Export code constructs an explicit versioned envelope without form state, credentials, headers or offer tokens. |
| Same relevant schema/reference checks; malformed examples fail visibly. | Shared final `Quiz` validator checks counts, unique q1–qN identifiers/wording, Source/passage identity, Source-context identity and citation ownership/verbatim text; existing Pydantic schema checks choices, answers, required fields and extra fields. Public API mutations cover missing metadata/Difficulty, mismatched counts, duplicates, bad choices/answer, missing references, fabricated quotes, extra credential field, invalid JSON and missing file. Invalid records return sanitized **503 `example_unavailable`**, no Quiz and zero provider calls. Browser coverage verifies both validation and connection failures leave a visible error, preserved generation settings, no question/exports and an enabled retry action. No replacement content or new generation is attempted. |
| Browser coverage proves journey, navigation, submission, evidence and parseable matching exports; provider boundary proves zero paid calls. | [Saved browser tests](../../frontend/tests/browser/examples.spec.ts), [generated browser regression](../../frontend/tests/browser/quiz.spec.ts), [public API/provider tests](../../backend/tests/test_examples.py). Real Next.js/FastAPI/rewrite for saved journeys; only the credits-exhausted response is browser-substituted. Malformed/unreachable HTTP responses are deliberately substituted in separate UI failure cases, while file/schema rejection is verified at the API boundary. |
| Document export continuity and session limitations. | [README saved example/download section](../../README.md#saved-example-and-downloads), in-app download help and the readable example state that downloads retain local copies, while sessions provide no accounts, shared Quiz links, persisted server history or cross-device continuation. No import/resume feature is claimed. Quiz downloads openly include the answer key before submission, consistent with the existing self-study design. |

## Validation

User confirmed the public saved-example API and browser/download seams before
tests were written. The API tracer first failed with 404, then passed. Malformed
record cases exposed missing reference/count checks before those checks were
added. The browser tracer first failed waiting for the absent entry point, then
passed through real saved playback and both downloads.

Final regression commands on 2026-12-04:

- `UV_CACHE_DIR=/tmp/99learn-uv-cache uv run --no-env-file --directory backend python -m pytest -q` — **144 passed** after the review regression below (143 in the initial implementation).
- Strict mypy on `main.py models.py provider.py pipeline.py offers.py` — **passed**.
- Ruff — **passed**.
- `npm --prefix frontend test` — **4 passed**.
- `npm --prefix frontend run typecheck` — **passed**.
- `PLAYWRIGHT_BROWSERS_PATH=/tmp/99learn-playwright UV_CACHE_DIR=/tmp/99learn-uv-cache npm --prefix frontend run test:browser` — **16 passed**.
- `npm --prefix frontend run build` — **passed** with process permission. The initial sandboxed build failed reading the TypeScript configuration subprocess output; the permitted build compiled and prerendered successfully.
- OpenAPI/TypeScript contracts regenerated together; regeneration produced **zero drift**, including after the required-Difficulty review fix.

Visual evidence uses real saved content at **390×844** and **1280×900**.
All four linked captures were opened and inspected. The entry remains above
generation controls; saved provenance, downloads, Score and expanded evidence
remain readable with no horizontal overflow in the browser assertions.
The established DESIGN.md system is preserved; no design-system rewrite.
The skill's first-viewport tool also confirmed the saved entry/action is wholly
visible at 390×844 and 1440×900. That production capture had only the frontend
running, so its click response establishes an error response, not successful
playback; the separate two-server Chromium tests establish playback.

## Verification limits

- These are local API/Chromium and production-build results. This branch was
  not deployed, so hosted packaging/routing and hosted downloads remain unverified.
- The retained generation was already genuinely performed in the linked earlier
  record. This ticket made no new paid calls and makes no claim about present
  provider availability, balances or billing.
- Model review remains fallible; no human factual/Question-quality review,
  physical-device, non-Chromium or screen-reader review is claimed.
- Only one real example is required/provided here. The later diverse review set
  remains outside this ticket. Downloads are inspectable files, not a supported
  import, shared-link or cross-device continuation protocol.

## Review

Initial implementation: `b8b4eb2`. The code-review skill ran Standards and Spec
reviewers in parallel with fresh contexts against pinned main
`bfdf724ffbb2e2d323298ea3b349f44ade5ccc95`.

### Standards

No documented-standard violations or concrete correctness defects found.

One optional **possible Duplicated Code** heuristic: the final Quiz validator
repeats the pipeline's sequential-ID and normalized-wording expressions. Shared
predicates could prevent future drift while preserving stage-specific errors.
This small maintenance suggestion is nonblocking; it is left unchanged to keep
this ticket focused. **0 hard violations, 1 optional heuristic.**

### Spec

The initial pass found no broad gaps. A focused follow-up confirmed one **P2**:
omitting `quiz.difficulty` from the retained file returned HTTP 200 and filled in
`easy`, contradicting the requirement to avoid fabricated defaults.

**Fixed:** the shared final Quiz requires explicit Difficulty; generation request
defaults remain unchanged. The public-API missing-Difficulty regression first
failed, then passed with sanitized HTTP 503. All 19 saved-API cases pass, with
no provider work. The OpenAPI and TypeScript contracts were regenerated.
The Spec reviewer independently reran the missing-Difficulty API regression,
confirmed resolution and found no new issue in the fix. **1 finding, fixed and
rechecked.**

Fixed application review copy and the single-valued Exa setting are not inferred
historical learning settings and were not reported as separate findings.

The full API, browser and Score suites, TypeScript, strict Python checks, Ruff,
production build and contract drift check were rerun after the fix. Final totals:
**144 API + 16 Chromium + 4 Score = 164 passing tests**.

### Interface finish review

An independent fresh-context reviewer opened all six supplied desktop/mobile
entry and Result captures and inspected the changed interface and tests.
Disposition: **ship**, no material interface findings. It confirmed preserved
design, saved provenance/date language, discoverable controls, Result/evidence
readability and no visible clipping. Its review did not rerun tests or establish
screen-reader, physical-device, other-browser or hosted behavior.

The readable Markdown copy's source trailing spaces were trimmed after the
staged whitespace check; the canonical JSON and its exact retained passages are
unchanged. Pre-existing local `GLOSSARY.md` and `docs/adr/` were read as required
but excluded from this ticket's commits; `challenge2.md` remains local and unstaged.
