---
name: 99Learn
description: A clear workplace learning interface using the requested 99 Group colors.
colors:
  primary: "#4b59a0"
  primary-dark: "#3b477f"
  tint: "#eceef8"
  accent: "#bc6a98"
  accent-tint: "#f4e9f0"
  accent-ink: "#854569"
  paper: "#f1f0ee"
  surface: "#faf9f7"
  ink: "#292b33"
  muted: "#626470"
  line: "#d0d1da"
  control-line: "#797d90"
  error: "#8a2e23"
  error-line: "#d9b0a7"
  error-tint: "#fff4ef"
typography:
  display: {fontFamily: "DM Sans, sans-serif", fontSize: "clamp(2rem, 4.5vw, 3rem)", fontWeight: 600, lineHeight: 1.16, letterSpacing: "-0.03em"}
  body: {fontFamily: "DM Sans, sans-serif", fontSize: "16px", lineHeight: 1.6}
rounded:
  chip: "6px"
  control: "7px"
  choice: "8px"
  surface: "12px"
components:
  button-primary: {backgroundColor: "{colors.primary}", textColor: "{colors.surface}"}
  button-secondary: {backgroundColor: "{colors.surface}", textColor: "{colors.ink}"}
  field: {backgroundColor: "{colors.surface}", textColor: "{colors.ink}"}
  settings-chip: {backgroundColor: "{colors.accent-tint}", textColor: "{colors.accent-ink}"}
  working-surface: {backgroundColor: "{colors.surface}", textColor: "{colors.ink}"}
---



# 99Learn interface

## Overview

A restrained workplace learning interface. Preserve the shared three-screen
shell, native controls and readable evidence. The user supplied blue/magenta.

## Colors

Tokens map to CSS properties with a `--` prefix in `frontend/app/globals.css`.
Blue owns actions, links, focus, selection and progress; deep blue owns hover.
Magenta marks the wordmark; its tint/ink pair styles settings chips. Use graphite
text, off-white surfaces and light paper. Red identifies errors. Small magenta
text uses dark ink. Verify text at 4.5:1 and control/focus boundaries at 3:1.

## Typography

Self-hosted DM Sans (`frontend/app/layout.tsx`); body 400, headings/controls 600.
Page headings follow display; Questions are 1.5–1.9rem, sections 1.4rem,
supporting copy 0.8–0.9rem. Preserve balanced headings and tabular Score numerals.

## Layout

Shell/main maxima: 1120px/744px. Outer padding: 40px, then 20px at 600px.
Surface padding: 32px, then 22px/18px at 600px. Settings stack at 400px,
submission at 600px. Navigation/downloads and long text wrap.

## Elevation & Depth

Flat surfaces with one border; no shadows.

## Shapes

Use the corner scale above; the magenta wordmark dot is circular.

## Components

Buttons: minimum 48px high; numbered navigation: 44px square. Fields have labels,
1px borders and invalid descriptions. Disabled opacity: 0.5. Focus: 3px blue,
4px offset. Secondary hover/selected choices use blue tint. Keep native radios,
text progress and evidence details/summary. Separate navigation from submission.
Only Result moves: 6px/200ms. Reduced motion disables it and button transitions.
Full component previews and motion/breakpoints are in `.impeccable/design.json`.

## Do's and Don'ts

- Do preserve brand primitives and readable neutrals.
- Do communicate state with labels and native controls alongside color.
- Don't use light magenta for small text on off-white.
- Don't add shadows or reveal correctness before submission.
