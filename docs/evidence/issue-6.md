# Issue #6 — Finish the accessible demo and verify deployment

Subsequent user-requested palette/setup changes and the newer frontend deployment
are recorded in the [brand palette follow-up](brand-palette.md). The records
below describe the original issue #6 verification and retain its screenshots.
The later [controlled hosted deadline check](issue-6-hosted-timeout.md) closes
the previously acknowledged AC5 expiry/termination verification gap.

Started on 2026-12-04 from freshly fetched `origin/main` at
`6a364ed7e4a121da49d7191a8276d629f8689ab5` on
`feat/issue-6-accessible-demo`. Scope is the integrated generation, Quiz and
Result journey, its usability, hosted verification and reviewer instructions.
The prior untracked glossary/ADRs are read-only context and excluded from commits.

## Acceptance evidence

| Acceptance criterion | Actual evidence and limits |
| --- | --- |
| Shared typography, hierarchy, controls, workplace tone; useful Topic examples and clear live/saved distinction. | Preserved the existing DM Sans, paper/white surfaces, teal controls and three-screen shell. Added visible Topic examples for historical Singapore housing prices, buyer objections and valuation, associated with the Topic input through `aria-describedby`. Live generation explicitly uses the owner's code/credits; the saved entry explicitly needs neither and preserves original dates. [Hosted entry, mobile](screenshots/issue-6-hosted-entry-390.png), [desktop](screenshots/issue-6-hosted-entry-1280.png), [320px entry](screenshots/issue-6-local-entry-320.png). |
| Navigation, selections, progress, incomplete guidance, Result, Source details and exports at narrow/desktop widths without clipping or lost controls. | New keyboard-only real saved-API journeys at **320, 768 and 1280px** cover native radios, Next, numbered navigation, retained answers, disabled incomplete submission, announced remaining Questions, Result focus, keyboard-expanded Sources and keyboard-activated Quiz/Result downloads. Existing journeys cover Previous and reload. Hosted saved journeys at **390 and 1280px** complete a known **1/5 (20%)** attempt, parse both files and compare the complete Quiz with the real API record. No overflow on Result in local journeys or entry/Quiz/Result in hosted checks. Inspection found clipped select text at 320px; settings now stack below 401px. Navigation buttons can wrap. [Hosted Quiz](screenshots/issue-6-hosted-quiz-390.png), [hosted Result](screenshots/issue-6-hosted-result-390.png), [320px Result](screenshots/issue-6-local-result-320.png). |
| Keyboard, labels/focus/selection/error states, accessible progress/failures, reduced motion and restrained Framer Motion. | Added a focus-visible skip link, focusable main target and focus restoration to the generation heading after Result. Generation and saved-example errors receive focus; denied-code and requested clarification fields expose invalid state and error descriptions. Native radios and details preserve keyboard semantics; selected answers use a border, fill and radio state. Remaining-answer guidance is a polite status. Loading now announces a stable message outside busy content; elapsed seconds remain visible outside the live status. Offer acceptance says it is opening supported Questions rather than claiming new research. Existing 6px/200ms Result motion remains; at 320px with reduced motion the browser checks **no Result transform and 0s button transition**. Actual DOM/focus and rendered checks, not a screen-reader audit or certification. |
| Integrated code handling, retained input, honest loading, clarification/refinement, timeouts, providers and exhausted-credit fallback; no client/public secrets. | Existing API/browser checks cover denied codes before provider calls, retained Topic/settings/code on failure, explicit geography/period clarification, shortfall/refinement, explicit five-Question offer, provider failure, exhausted credits, refusal and timeout; no automatic retries. New browser test observes stable loading then provider failure and public saved recovery. Hosted checks verify missing/invalid codes through **both** origins and the actual visible/focused access failure. Saved contexts observe **zero generation requests**. The **final six hosted JavaScript assets**, plus seven from the earlier live run, and both hosted exports were checked against locally configured secret values. Public records contain no configured code/key or request headers. [Final local secret scan](issue-6-secret-scan.json) also passed. Exhaustion/provider/timeout failures were simulated locally; they were not deliberately caused in production. |
| Attempt hosted frontend/backend on Vercel; verify routing, enforcement, deadlines, valid generation, failure and saved exports. | **Both deployed and verified.** [Live demo](https://99learn-web.vercel.app), [backend health](https://99learn-api.vercel.app/api/health). [Deployment identities/source hashes/runtime](issue-6-deployment.json), [real public browser record](issue-6-hosted-public.json), [one real paid generation](issue-6-hosted-live.json). Valid generation completed in **16,565ms**, exactly **one outgoing POST**, followed by submission and expanded Source evidence at 390px with reduced motion. Actual hosted denied-code failure and public saved/export journeys also passed. After the paid attempt, a CSS-only control-contrast refinement was deployed and the unpaid hosted journey repeated; both frontend identities are retained without claiming a second paid run. Deployed backend: **Python 3.12, timeout 95s**. Application deadline 90s, browser abort 95s, local Next proxy 95s. Vercel's [external rewrite limit is 120s](https://vercel.com/docs/limits#proxied-request-timeout); the local proxy setting is not evidence of that platform limit. **Hosted expiry/termination now verified in isolated Vercel deployments** with the unchanged application/frontend and a slow fake provider: structured timeout in **90,338ms**, provider cancellation at **90,000ms**, and actual platform cutoff at **95,001ms**. Saved recovery and exports pass afterward. [Controlled hosted evidence](issue-6-hosted-timeout.md) retains both attempts and cleanup; the public demo/provider were not deliberately stalled. Local API tests separately verify cancellation and shrinking per-call deadlines. |
| If hosting blocked, document blocker and preserve reproducible local demo without inventing a URL. | Hosting succeeded, so no outstanding hosting blocker. Initial sandbox DNS/socket restrictions were resolved with approved command execution; no application workaround or bypass was added. `./scripts/dev.sh` remains the reproducible two-server local path. Saved playback requires no provider credentials. No invented deployment or URL. |
| Existing generation API, scoring and browser checks; proportionate keyboard/mobile/reduced-motion inspection; report findings/fixes. | **144 API + 4 Score + 22 Chromium = 170 passed.** TypeScript, strict mypy, Ruff and production build passed. Tests exercise actual FastAPI/Next rewrite with OpenRouter substituted, except separately labelled UI response simulations. TDD regressions first failed on absent Topic descriptions, inactive error focus, absent skip navigation and unstable loading status; each passed after its change. Keyboard paths use Tab/Enter/Space, including downloads and Sources. Rendered entry, Quiz and expanded Result captures were opened/inspected; concrete 320px clipping was fixed. No physical-device, other-browser, screen-reader or human Question-quality review is claimed. |
| Current setup/demo settings, private shared-code guidance, session/answer-key limitations, deployment status, excluded assessment brief. | [README](../../README.md#reviewer-walkthrough) documents required server-only settings, local run, demo steps, private owner-to-reviewer code delivery, provider caps, public saved fallback and repeatable unpaid/paid verification commands. Session/answer-key/export limitations remain explicit. `challenge2.md` remains ignored and never staged or committed; pre-existing untracked glossary/ADRs also remain outside this ticket. |

## Validation commands

```bash
UV_CACHE_DIR=/tmp/99learn-uv-cache uv run --no-env-file --directory backend python -m pytest -q
UV_CACHE_DIR=/tmp/99learn-uv-cache uv run --no-env-file --directory backend mypy main.py models.py provider.py pipeline.py offers.py
UV_CACHE_DIR=/tmp/99learn-uv-cache uv run --no-env-file --directory backend ruff check .
npm --prefix frontend test
npm --prefix frontend run typecheck
PLAYWRIGHT_BROWSERS_PATH=/tmp/99learn-playwright UV_CACHE_DIR=/tmp/99learn-uv-cache npm --prefix frontend run test:browser
npm --prefix frontend run build
PLAYWRIGHT_BROWSERS_PATH=/tmp/99learn-playwright node scripts/demo_public_smoke.mjs https://99learn-web.vercel.app https://99learn-api.vercel.app
PLAYWRIGHT_BROWSERS_PATH=/tmp/99learn-playwright node scripts/hosted_browser_smoke.mjs https://99learn-web.vercel.app docs/evidence/issue-6-hosted-live.json
```

The last command is **paid**, performs one request and has no retry loop. The
public script performs only denied generation requests and saved GET playback.
Both use installed Playwright Chromium. Local suites require free ports 3000/8000
and refuse server reuse. Root `.env` is ignored; scripts never print its secrets.

Provider key endpoint before/after: cap **$2.50**, usage **$0.36809953 →
$0.39504578**, remaining **$2.13190047 → $2.10495422**. This is the observed
key accounting delta (**$0.02694625**), not a guarantee about delayed search
charges, account-wide billing or future availability. No cap was increased.

## Findings and verification limits

- Impeccable context/design guidance and its polish/craft-floor references were
  used to preserve the existing interface. Its screenshot helper could not find
  Chromium; Playwright's installed Chromium supplied the actual captures and
  inspection. No design-system rewrite or additional screen was introduced.
- Fixed errors losing keyboard focus, lack of return focus, missing Topic
  examples, suppressed/noisy progress announcements narrow select clipping and input boundaries below 3:1 contrast. The control border is now `#758b7e`; text/selection/focus retain the established darker palette.
- Hosted valid generation and access failure are real. Provider outage,
  exhaustion and timeout UI responses are controlled tests; the public saved
  endpoint independently avoids provider work at the API boundary.
- Deadline settings and controlled hosted expiry are verified in the subsequent
  [timeout evidence](issue-6-hosted-timeout.md).
  Model review remains fallible. Agent inspection and browser automation are
  separate from human factual review and assistive-technology testing.

## Review

Implementation commit: `9781141`. The code-review skill ran separate fresh-context
Standards and Spec reviewers against pinned starting main
`6a364ed7e4a121da49d7191a8276d629f8689ab5`. Both reviews were read-only, made no
paid requests and did not independently rerun the test suite.

### Standards

No documented-standard violations found. Changes preserve the DESIGN.md shell,
palette, native radio semantics, separate navigation/submission and reduced-motion
Result behavior. Domain language and browser-held Quiz attempt state remain
consistent with the glossary and ADRs. The commit follows Conventional Commits.

No actionable baseline code smells found; the repeated field accessibility
conditions are small and sufficiently clear. All **13 backend and 20 frontend**
recorded source hashes match current files. Representative mobile entry/Result
and desktop Quiz screenshots conform to the documented interface.

The reviewer suggested clarifying asset counts: seven belong to the earlier
live run, six to the final unpaid check. The acceptance table now distinguishes
them. This was a traceability clarification, not an application defect.

### Spec

No actionable findings, scope creep or incorrect-looking implementation. Changes
stay within issue #6: focused accessibility/layout polish, proportionate browser
coverage, deployment evidence and reviewer instructions.

At that review, deadline settings were verified but actual hosted expiry was
unverified; the subsequent [controlled check](issue-6-hosted-timeout.md) closes
that gap. Physical devices, screen
readers, other browsers and human factual review remain unverified. Tests cover
keyboard journeys at 320/768/1280px, focus/error descriptions, downloads, Sources
and reduced motion without claiming comprehensive accessibility certification.
Live success precedes the final CSS-only deployment; separate identities and
repeated final unpaid checks are documented without claiming another paid run.

Representative 320px entry and 390px Quiz captures showed no clipping/lost
controls. The reviewer cross-checked the smoke script, deployment/public/live
records, changed UI and existing clarification/failure tests.

**Review totals: Standards 0 actionable findings, Spec 0 actionable findings;
no unresolved implementation defect on either axis.** No code fix or additional
paid generation was needed. Only evidence clarification/review documentation
and the refreshed passing secret-scan record changed after review.
