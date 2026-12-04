# Current-market source dates and explicit learning modes

The owner’s complete request (Current markets, Current Singapore private
residential prices, ten Questions, easy, Singapore) stopped before generation
because the app relied on optional search publication metadata. The existing
90-day publication and Reporting-period requirements remain in force.

## Change and evidence

- `backend/tests/test_source_dates.py` first reproduced the exact shortfall at
  the public API: a dated returned passage still produced `evidence_shortfall`.
- The pipeline now verifies explicit publication labels, ISO date/timestamp and
  English dates, same-page HTML publication metadata, and URA media release
  dates immediately below the matching article heading. Every date retains its
  exact supporting value and source URL. Updated/retrieved dates, URL years,
  unrelated articles, ambiguous dates and future dates never establish freshness.
- Up to five missing-date HTTPS lookups run concurrently, each capped at five
  seconds and 512 KB, under a seven-second/shared-deadline ceiling. Public DNS
  is checked and the connection pinned to the resolved IP with the original TLS
  hostname. Private addresses, custom ports, credentials and redirects are
  rejected. No provider key/code/cookies are sent. Lookup failures stay unknown;
  page text does not become additional Question evidence.
- The form submits its selected temporal scope. Historical periods need a year
  before paid work; mismatched Topic/mode combinations stop before research.
  Existing API callers can omit the mode for automatic classification.
- Failure reasons distinguish absent passages, unverified dates, old publications,
  market-context rejection and an insufficient set of passing Questions. The
  interface preserves input and makes no automatic generation retry.
- Real quarter spellings such as “3rd Quarter 2026” and “3Q2026” retain their
  original wording and use the same quarter-end freshness check.

## Actual live findings

[The first bounded attempt](local-attempt.json) made two provider calls and
returned `evidence_shortfall`; reported cost was US$0.01316425. No Questions were
published. It exposed additional real markup: a Published/slash/time label,
WebPage JSON-LD, and URA’s visible release header instead of `datePublished`.
These formats were fixed and tested using captured pages without more paid
attempts. [Date verification](date-verification.json) records three qualifying
recent publications, one July publication rejected despite a recent update,
and one unknown date. This is date verification, not a successful live Quiz.

[Release checks and hashes](release.json) record the exact verification and
spending boundaries. Production and final live outcomes are recorded below
when observed; earlier evidence is preserved.

## Limits

The 90-day rule is unchanged; “latest available release” remains a separate
product-policy decision. Date verification is conservative and publisher markup
can change. Redirects, PDFs, paywalls, unavailable pages and unsupported metadata
can leave dates unknown. Scope classification and Question review remain
fallible. Passing fixtures do not establish live Question quality or successful
ten-Question generation.

## Production verification

Runtime commit `3746dc7` deployed to both production projects; IDs and runtime
hashes are in `release.json`. [Unpaid hosted checks](hosted-public.json) passed
health, missing/invalid access codes, and all three saved Quiz/Result/export
flows at 390px and 1280px. Deployed screens were inspected at 390px and 1440px.
Local checks passed 201 API tests, 30 browser tests, four Score tests, strict
Python/TypeScript checks, Ruff and the production build. A sandboxed build
initially could not parse its TypeScript subprocess output; the unrestricted
build passed. An old generic error-heading assertion was updated to the new
specific heading before the full browser suite passed.

The [exact hosted ten-Question attempt](hosted-attempt.json) sent one request,
but the browser checker lost its connection and did not retain the response.
[Production invocation/runtime logs](hosted-log-verification.json) independently
confirm HTTP 422 after 77.198 seconds and four successful provider requests:
the date gate passed and generation/review ran. Without the response body this
cannot be classified as a five-Question offer versus withholding. **A successful
live ten-Question Quiz is not claimed.** The checker was corrected to await the
response without depending on a transient loading message; an unpaid invalid-code
regression confirmed that it retains a fast HTTP 403 response correctly.

The two planned paid attempts are complete. [Before](budget-before-hosted.json)
and [after](budget-after-hosted.json) counters show US$0.74905642 remaining under
the unchanged US$2.50 cap. The observed increase across this work is US$0.053264;
reporting delay/concurrent requests mean this is not an exact invoice. No
additional paid attempt will run without the owner's authorization.

## Owner-authorized final follow-up

The owner explicitly approved one additional controlled live request, for three
paid attempts total. [The follow-up](hosted-follow-up.json) sent the exact same
ten/easy/Singapore inputs once, without retries. Chromium did not retain a
response before its 105-second capture deadline.

[Independent frontend/backend records](hosted-follow-up-log-verification.json)
confirm **HTTP 504** from both projects and a **90.011-second** backend duration.
Runtime logs show five successful provider HTTP responses/requests and four
successful Source page fetches: the original missing-publication-date gate is
fixed in this path, but generation/review reached the shared deadline. This
release does **not** demonstrate a successful live ten-Question current-market
Quiz. No timeout, call cap, quality gate or model setting was loosened to obtain
a pass. The remaining live generation/latency limitation is explicit.

[Final counters](budget-after-follow-up.json) show US$0.63914892 remaining under
the unchanged US$2.50 cap; the observed increase from the initial snapshot is
US$0.16317150. Counters can lag or include concurrent usage, so this is not an
exact invoice. No more paid checks will run. The browser checker now also
records request-failure events and visible UI errors when a response is lost;
this observability improvement does not establish why these browser captures
failed and is not presented as an app fix.
