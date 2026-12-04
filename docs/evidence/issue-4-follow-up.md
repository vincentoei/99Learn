# Issue #4 targeted follow-up

The user requested bounded live ten-Question and historical checks, a coordinated
frontend/backend release check, and fixes for concrete failures. PR #10 remains
unmerged. Production aliases and environment configuration are unchanged.

## Observations and fix

| Check | Actual result |
| --- | --- |
| [Ten Questions, medium, live API](issue-4-ten-live.json) | HTTP 200, ten Questions, four paid calls, 22.062s, reported cost US$0.035899. Inspection found direct-recall Questions incorrectly accepted as medium. This is a before-fix quality failure despite structural success. |
| [Singapore private residential prices, Q1 2020, live API](issue-4-historical-live.json) | HTTP 422 `evidence_shortfall`, four paid calls, 16.870s, reported cost US$0.0260155. Model review approved, but Source context did not occur verbatim in the selected passages. The deterministic gate withheld the draft. The draft also included an out-of-Topic commercial-property Question; no draft reached the Learner. |
| [Coordinated hosted Preview check, before fix](issue-4-hosted-before-review-fix.json) | Ten medium Questions completed through Result in a production-built frontend backed by the matching deployed API. Generation took 22.885s, four paid calls, reported cost US$0.03317125. Selecting each first choice correctly produced 3/10 (30%). Historical input returned an honest shortfall in 13.540s, four calls, US$0.02558125, retaining Singapore and Q1 2020. These before-fix Quizzes must not be cited as proof of Difficulty quality. |
| [Exact-draft replay with one fresh review after fix](issue-4-difficulty-review-replay.json) | Research and Questions held fixed from the live ten-Question capture. Before review approved; after review rejected the known recall item as `identify`. One new paid review, 5.831s. Historical usage in replayed call records is not additional billing. |
| [Fresh ten-medium attempt after fix](issue-4-ten-live-after-review-fix.json) | HTTP 422 `evidence_shortfall`, four paid calls, 28.929s. Review identified recall-heavy Questions and withheld them. This verifies stricter rejection, not a successful medium Quiz or universal semantic accuracy. |

The old review only returned a `matches_difficulty` boolean. It could echo the
requested label without identifying the actual mental operation. Review now must
classify each Question as `identify`, `interpret` or `apply` and state the concrete
reasoning required. The server independently matches that type to easy, medium
or hard. Prompts explicitly distinguish interpreting/comparing from paraphrased
recall and decorative scenarios. Source/date/support gates and the five-call,
90-second allowance remain intact.

The new public-API regression was red before the change (`review_schema` failure
instead of accepted review semantics), then green after implementation. Three
controlled cases reject a conflicting reasoning type even when
`matches_difficulty` is true. Controlled review fixtures simulate the external
reviewer; they are not measurements of real model classification accuracy.

## Preview setup and cleanup

[Sanitized deployment, routing and cleanup evidence](issue-4-preview-before-review-fix.json).
Both Preview builds were READY at `9608858`. Hosted checks verified health through
both origins, missing/invalid demo-code denial, unsupported-count rejection,
seven browser bundles without the configured server secrets, selection/Result
reload persistence, hidden correctness before submission, expected scoring,
Source/date labels and no mobile overflow or browser errors.

Automatic approval review initially rejected a persistent Preview secret transfer.
The user explicitly approved the Preview setup. The linked projects were not
Git-connected, so branch-specific variables were unavailable; deployment-only
overrides were used. Values were read from process environment, never CLI argument
values, public bundles or committed files. Temporary access was limited to the
new Preview URLs and removed after testing. Both Preview URLs again require
Vercel authentication. Production aliases still target their original deployments.

Before-fix screenshots: [ten-Question Result](screenshots/issue-4-live-ten-before-review-fix.png),
[historical shortfall](screenshots/issue-4-live-historical-shortfall.png).

## Validation and remaining limits

After the Difficulty fix: **125 API tests, 12 Chromium flows, 4 Score tests pass**;
strict Python/TypeScript checking and Ruff pass. The production build also passes. The final coordinated Preview verification
with this fix is recorded below.

The fix improves observed review behavior and enforces consistent reasoning-type
reports. It cannot guarantee semantic classification, Source authority, factual
accuracy or editorial quality. Historical successful publication and live ten-to-five
acceptance remain unverified; their controlled-fixture paths pass. The observed
historical shortfalls are retained honestly. No gates were weakened to manufacture
a successful historical Quiz. No human review is claimed.

## Fixed coordinated Preview verification

Both application builds were READY at `df3d773`:

- API: `dpl_7DShu4wtQxq6Y3ZdXXTFUF4A88V5`.
- Frontend: `dpl_8MdSsAWs9x8f85UMPWBxvxu74fek`, built with its rewrite pointing
  to that exact API Preview.

[Hosted responses and browser assertions](issue-4-hosted-after-review-fix.json);
[deployment and cleanup record](issue-4-preview-after-review-fix.json).

| Fixed-build browser case | Actual result |
| --- | --- |
| Ten Questions, easy | Honest `evidence_shortfall`, 22.460s, four paid calls, reported US$0.03463375. No partial Quiz; Topic/count retained. Successful post-fix ten-Question publication remains unverified. |
| Singapore Q1 2020, five/easy | Honest `evidence_shortfall`, 19.412s, four paid calls, reported US$0.0296605. Singapore and Q1 2020 retained in the form. |
| Default valuation Topic, five/easy | **Complete Quiz → Result passed**, 27.228s, five paid calls including the single allowed repair and re-review, reported US$0.04267495. First-choice selections produced the expected **1/5 (20%)**. Incomplete submission was blocked; correctness stayed hidden until submission; selections and Result survived reload; Citation passages and distinct Publication/Reporting/retrieval metadata displayed; no horizontal overflow or browser errors. |

The fixed hosted preflight also passed direct/rewrite health, missing/invalid
access-code denial and unsupported-count rejection. Seven frontend bundles were
checked for the configured server key/code; neither secret appeared. The code
was absent from browser session storage.

Screenshots: [fixed Result](screenshots/issue-4-fixed-preview-result-mobile.png),
[ten-Question shortfall](screenshots/issue-4-fixed-ten-shortfall.png),
[historical shortfall](screenshots/issue-4-fixed-historical-shortfall.png).

Temporary access was removed again after the fixed checks. Both new Preview URLs
return 302 without Vercel authentication; the API URL-specific exception and
frontend share link are revoked. Production aliases remain on
`dpl_4BK96hWGPhXtBaj2qbY7vXVmKBqa` (API) and
`dpl_2fqzKr7roe2Vuar9ntFbLzptsruQ` (frontend). No production environment changes,
promotion, Git integration or PR merge were performed.

Across this targeted follow-up there were nine manually initiated checks and
34 new paid provider calls, reported total **US$0.27681995**. Each generation
attempt stayed inside the existing allowance; the exact-draft review used one
fresh paid call. [Usage breakdown](issue-4-follow-up-usage.json). Replayed historic
usage is excluded; these reports are not a reconciled invoice.

## Independent review

Two fresh reviewers checked `git diff 9608858...df3d773` after the implementation
commit. Standards: no documented violations or material baseline smells. Spec:
no concrete violations or unrelated scope expansion; the new type check matches
the issue's Difficulty definitions. Both noted the fixed Preview verification
was pending in that commit; the completed record above resolves that gap. The
optional opaque provider reasoning payload was removed from the replay artifact.

Final local validation: 125 API tests, 12 Chromium flows, 4 Score tests, strict
Python/TypeScript, Ruff, production build and generated-contract checks pass.
The updated PR's remote CI status is verified separately after pushing.
No human check is needed for this targeted verification; no human quality review
or universal model correctness is claimed.
