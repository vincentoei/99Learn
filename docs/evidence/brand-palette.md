# Brand palette and Impeccable setup follow-up

The user requested the familiar 99 Group palette: primary blue `#4b59a0`,
magenta `#bc6a98`, slightly darkened white and graphite rather than pure black.
This follow-up preserves the existing three-screen layout and behavior.

## Changes

- Blue owns actions, links, focus, selection borders, radio accents and progress.
- Exact magenta marks the wordmark. Magenta-tinted settings chips use darker
  magenta text: the requested magenta itself is 3.53:1 on off-white, so it is
  unsuitable for small text there.
- Off-white surfaces are `#faf9f7`, the canvas is `#f1f0ee` and graphite text is
  `#292b33`. Error colors retain their distinct semantic role.
- Replaced misleading teal token names and remaining pure-white surfaces.
- Documented normative tokens in [DESIGN.md](../../DESIGN.md), with canonical
  Colors/Typography/Components and other sections in the linked
  [full guide](../../.impeccable/design-full.md). The compact root map keeps
  context small. The [sidecar](../../.impeccable/design.json) supplies color
  metadata, motion/breakpoints and seven actual component previews.
- Set `.impeccable/config.json` to `buildPath: code`, matching this app's
  existing implementation workflow; preserved local hook consent settings.
- Updated the existing surface brief to reference blue/magenta and neutral roles.

## Evidence

[Machine-readable checks](brand-palette-checks.json) record **zero doctor
findings**, **14 passing contrast pairs**, **22 passing browser tests**, the
passing production build and actual Vercel frontend identity/source hashes.
Blue/off-white is **6.17:1**; dark magenta on its tint is **5.82:1**. Contrast
calculations use the actual CSS token values and the WCAG relative-luminance
formula. These are targeted checks, not comprehensive accessibility certification.

Local browser regressions exercise generation, clarification/shortfall/provider
failures, saved playback, exports, keyboard navigation and reduced motion,
including 320/768/1280px. Production build includes TypeScript checking. No
backend code changed; API and Score suites were not rerun for this CSS follow-up.

The updated [live demo](https://99learn-web.vercel.app) passed the existing
**unpaid** hosted smoke check, retained separately in the
[new public record](brand-palette-hosted-public.json). It verifies actual routing,
missing/invalid codes and visible error recovery, saved Quiz/Result, Source
details, reload, parseable exports and public-asset/export secret exclusion at
390/1280px. Saved contexts observe zero generation requests. No new paid
generation was made; original issue #6 live evidence remains historical.

Rendered captures were opened/inspected: [320px entry](screenshots/brand-palette-entry-320.png),
[hosted mobile Quiz](screenshots/brand-palette-quiz-390.png),
[desktop Result](screenshots/brand-palette-result-1280.png). Typography, layout,
selection/focus states and exports remain usable. Original issue #6 records
and screenshots are preserved; this file records the subsequent palette.

Verification limits remain: no physical-device, screen-reader or other-browser
review and no new human Question-quality review. The later
[controlled hosted timeout verification](issue-6-hosted-timeout.md) separately
closes the deadline-expiry gap.
