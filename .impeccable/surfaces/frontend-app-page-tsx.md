---
version: 1
slug: "frontend-app-page-tsx"
primary_target: "frontend/app/page.tsx"
related_targets: []
---

# Issue #5: saved playback and downloads

Mode: Operate. Extend the existing single-page Quiz journey for public reviewers.
Scope: one saved real Quiz, clear provenance and dates, Quiz/Result downloads,
and visible loading/unavailable states. Preserve generation and navigation.

## Direction contract

THESIS: Make the real saved Quiz available before the generation form, with a
direct action that requires no code or credits.

OWN-WORLD: Inherit DESIGN.md's off-white surfaces, graphite ink, blue controls, magenta accents, DM Sans,
native radios, borders and generous spacing. Add no new visual identity.

STORY: Reviewers identify saved content, take the existing Quiz, submit and
inspect evidence, then download complete JSON with original dates and settings.

FIRST VIEWPORT: Keep the incumbent header and introduction. Place the saved
entry with Play saved example above generation settings. During a session, show
the saved timestamp and download controls above the existing task content.

FORM: seed: none (pinned). User requested “through the same Quiz/Result journey”.
The signature interaction remains choosing answers, navigating, then revealing
evidence only on submission; preserve the reduced-motion-aware Result entrance.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
