---
name: 99Learn
description: Restrained workplace learning in blue, magenta and graphite.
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

<!-- impeccable:design-map -->
Name: 99Learn
Colors: primary: primary #4b59a0; secondary: accent #bc6a98; neutral: paper #f1f0ee; primary: primary-dark #3b477f; primary: tint #eceef8; secondary: accent-tint #f4e9f0; secondary: accent-ink #854569 (+8 more in the sidecar)
Radius: chip 6px, control 7px, choice 8px, surface 12px
Map: .impeccable/design.json
Map: frontend/app/globals.css
Full: .impeccable/design-full.md (read a section when you need its detail)
