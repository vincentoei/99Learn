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
