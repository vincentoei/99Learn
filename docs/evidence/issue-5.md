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
| Same relevant schema/reference checks; malformed examples fail visibly. | Shared final `Quiz` validator checks counts, unique q1–qN identifiers/wording, Source/passage identity, Source-context identity and citation ownership/verbatim text; existing Pydantic schema checks choices, answers, required fields and extra fields. Public API mutations cover missing metadata, mismatched counts, duplicates, bad choices/answer, missing references, fabricated quotes, extra credential field, invalid JSON and missing file. Invalid records return sanitized **503 `example_unavailable`**, no Quiz and zero provider calls. Browser coverage verifies both validation and connection failures leave a visible error, preserved generation settings, no question/exports and an enabled retry action. No replacement content or new generation is attempted. |
| Browser coverage proves journey, navigation, submission, evidence and parseable matching exports; provider boundary proves zero paid calls. | [Saved browser tests](../../frontend/tests/browser/examples.spec.ts), [generated browser regression](../../frontend/tests/browser/quiz.spec.ts), [public API/provider tests](../../backend/tests/test_examples.py). Real Next.js/FastAPI/rewrite for saved journeys; only the credits-exhausted response is browser-substituted. Malformed/unreachable HTTP responses are deliberately substituted in separate UI failure cases, while file/schema rejection is verified at the API boundary. |
| Document export continuity and session limitations. | [README saved example/download section](../../README.md#saved-example-and-downloads), in-app download help and the readable example state that downloads retain local copies, while sessions provide no accounts, shared Quiz links, persisted server history or cross-device continuation. No import/resume feature is claimed. Quiz downloads openly include the answer key before submission, consistent with the existing self-study design. |

## Validation

User confirmed the public saved-example API and browser/download seams before
tests were written. The API tracer first failed with 404, then passed. Malformed
record cases exposed missing reference/count checks before those checks were
added. The browser tracer first failed waiting for the absent entry point, then
passed through real saved playback and both downloads.

Final regression commands on 2026-12-04:

- `UV_CACHE_DIR=/tmp/99learn-uv-cache uv run --no-env-file --directory backend python -m pytest -q` — **143 passed**.
- Strict mypy on `main.py models.py provider.py pipeline.py offers.py` — **passed**.
- Ruff — **passed**.
- `npm --prefix frontend test` — **4 passed**.
- `npm --prefix frontend run typecheck` — **passed**.
- `PLAYWRIGHT_BROWSERS_PATH=/tmp/99learn-playwright UV_CACHE_DIR=/tmp/99learn-uv-cache npm --prefix frontend run test:browser` — **16 passed**.
- `npm --prefix frontend run build` — **passed** with process permission. The initial sandboxed build failed reading the TypeScript configuration subprocess output; the permitted build compiled and prerendered successfully.
- OpenAPI/TypeScript contracts regenerated together; final drift verification is recorded with the review below.

Visual evidence uses real saved content at **390×844** and **1280×900**.
All four linked captures were opened and inspected. The entry remains above
generation controls; saved provenance, downloads, Score and expanded evidence
remain readable with no horizontal overflow in the browser assertions.
The established DESIGN.md system is preserved; no design-system rewrite.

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

Implementation commit and independent Standards/Spec review outcomes will be
recorded here after the first commit. Pre-existing local `GLOSSARY.md` and
`docs/adr/` were read as required but are excluded from this ticket's commits;
`challenge2.md` remains local and unstaged.
