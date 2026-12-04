---
name: 99Learn
description: Playful Swiss Modernism for curious property learners.
colors:
  paper: "#f6f3e9"
  surface: "#fffdf6"
  ink: "#24243a"
  muted: "#585867"
  primary: "#434fa0"
  primary-dark: "#303c86"
  tint: "#e8eaf6"
  accent: "#b85c8b"
  accent-tint: "#f1dce7"
  accent-ink: "#80375b"
  line: "#d0cfc7"
  control-line: "#777789"
  error: "#8a2e23"
  error-line: "#d9b0a7"
  error-tint: "#fff4ef"
  citron: "#e6ed79"
typography:
  display:
    fontFamily: "DM Sans, sans-serif"
    fontSize: "clamp(3.2rem, 6.8vw, 6rem)"
    fontWeight: 750
    lineHeight: 0.98
    letterSpacing: "-0.04em"
  headline:
    fontFamily: "DM Sans, sans-serif"
    fontSize: "clamp(2rem, 4.5vw, 3rem)"
    fontWeight: 750
    lineHeight: 1.16
    letterSpacing: "-0.04em"
  question:
    fontFamily: "DM Sans, sans-serif"
    fontSize: "clamp(1.5rem, 3vw, 1.9rem)"
    fontWeight: 750
    lineHeight: 1.3
    letterSpacing: "-0.02em"
  title:
    fontFamily: "DM Sans, sans-serif"
    fontSize: "1.4rem"
    fontWeight: 600
    lineHeight: 1.35
    letterSpacing: "-0.015em"
  body:
    fontFamily: "DM Sans, sans-serif"
    fontSize: "16px"
    lineHeight: 1.6
  label:
    fontFamily: "DM Sans, sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: 1.6
rounded:
  square: "0"
  control: "3px"
  chip: "6px"
  navigation: "7px"
  choice: "8px"
  circle: "50%"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  section: "48px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.surface}"
    rounded: "{rounded.control}"
    padding: "10px 20px"
  button-primary-hover:
    backgroundColor: "{colors.primary-dark}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "10px 20px"
  button-secondary-hover:
    backgroundColor: "{colors.tint}"
  field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "11px 14px"
    width: "100%"
  guide-option:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "12px 14px"
  guide-option-selected:
    backgroundColor: "{colors.tint}"
    textColor: "{colors.primary-dark}"
    padding: "11px 13px"
  working-surface:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.square}"
    padding: "32px"
  settings-chip:
    backgroundColor: "{colors.accent-tint}"
    textColor: "{colors.accent-ink}"
    rounded: "{rounded.chip}"
    padding: "4px 12px"
  answer-choice:
    rounded: "{rounded.choice}"
    padding: "16px"
  question-index:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.navigation}"
    width: "44px"
    height: "44px"
---

# Design System: 99Learn

## Overview

**Creative North Star: "Playful Swiss Modernism"**

An orderly editorial grid supports big, tightly spaced typography and joyful flat geometry. Cream paper, crisp blue actions, magenta circles and citron accents make property learning feel approachable. DM Sans connects the expressive home to focused Quiz and evidence-reading surfaces.

The home introduces the personality; task screens give room to clear labels, choices and Source passages. Decorative geometry carries no information and stays outside Quiz controls. Native interaction, visible focus and reduced motion are part of the visual system.

**Key Characteristics:**

- Oversized, compact headlines against generous paper space.
- Asymmetric compositions anchored by precise rules and grids.
- Blue actions, magenta supporting emphasis and citron punctuation.
- Flat surfaces with crisp borders and minimal corner rounding.

## Colors

Warm neutrals support the established blue and magenta identity, with citron for playful emphasis. Frontmatter values are normative and match the effective CSS variables.

### Primary

- **Curiosity Blue** (`primary`): actions, headline accents, radio controls, progress, focus and selected borders.
- **Deep Blue** (`primary-dark`): primary hover and interactive supporting text.
- **Blue Wash** (`tint`): selected choices, answered navigation and hover feedback.

### Secondary

- **Learning Magenta** (`accent`): decorative circles, brand dot and saved-example section rule.
- **Magenta Ink** (`accent-ink`): readable settings-chip text.
- **Magenta Wash** (`accent-tint`): informational chips and text selection.

### Tertiary

- **Citron** (`citron`): decorative disc, arrow and numbered Rules markers.

### Neutral

- **Cream Paper** (`paper`) covers the page; **Warm Surface** (`surface`) distinguishes controls and working areas.
- **Indigo Ink** (`ink`) is the reading color; **Muted Ink** (`muted`) supports help text and metadata.
- **Paper Rule** (`line`) separates content; **Control Stroke** (`control-line`) defines editable and selectable boundaries.
- **Error Ink**, **Error Stroke** and **Error Wash** (`error`, `error-line`, `error-tint`) group failure notices and invalid controls.

**The Color Has a Job Rule.** Keep blue associated with interaction. Use magenta and citron for identity and supporting accents; correctness and selection also need text, borders or native state.

## Typography

**Display and Body Font:** locally hosted DM Sans, with a sans-serif fallback. No separate decorative or monospace family is used.

Display text is heavy and tightly tracked; body text is open and readable. Use the frontmatter roles for exact values. The home display scales down at tablet and mobile breakpoints. Question headings use the smaller, more relaxed `question` role. Section titles use `title`; visible form labels use `label`.

Introductory text is slightly larger than body on desktop. Help text and metadata are smaller. Progress, Question navigation, Scores and date metadata use tabular numerals. Introductory lines stay around 62 characters and support copy within 75 characters where the layout allows.

**The Reading First Rule.** Reserve compressed display treatment for headlines. Choices, explanations and Evidence passages retain comfortable spacing; quoted evidence uses a line height of 1.7.

## Layout

The application shell is centered with a maximum width of 1280px and horizontal padding of 40px, reduced to 20px at 600px. Its header has a minimum height of 108px, reduced to 80px on mobile. Quiz, Result and Rules reading surfaces are capped at 800px.

Setup uses a two-column grid: saved examples occupy the narrower left column and generation the wider right column, separated by 48px. It stacks at 800px with a 28px gap. Paired settings stack at 400px. Working surfaces have 32px padding, reduced to 22px vertically and 18px horizontally at 600px.

The home is one viewport-oriented section with Start Quiz and Read Rules linking to separate setup and reading pages. Its shell has a minimum height of 100svh, maximum width of 1600px and 5vw gutters. The hero splits copy and decorative geometry into a 1.25:1 grid. At 600px the large composition is hidden, two small accent circles remain, gutters become 24px and content forms one column. At mobile heights of 650px or less those circles are hidden. Short desktop viewports reduce the header, headline and composition sizes.

**The Content Can Grow Rule.** The home is designed to fit ordinary screens without scrolling. Preserve natural scrolling for short viewports, enlarged text and zoom; never clip content to enforce the composition.

## Elevation & Depth

There are no box shadows. Depth comes from paper and surface tones, overlapping flat home geometry and border weight. Working surfaces carry a blue top rule; saved examples carry a magenta rule. Interaction uses color changes and clear outlines.

Button backgrounds change with a short ease-out transition. Result entry moves vertically by 6px over 200ms. Reduced motion removes animations and transitions.

## Shapes

Controls use crisp small corners (`control`); working surfaces are square. Informational chips, Question indices and answer rows use their distinct small-radius tokens. Circles appear in the brand dot, decorative accents and numbered Rules markers. Home geometry includes a rotated blue rectangle, magenta circle, citron disc and outlined square.

Use fine borders for grouping, a 3px top rule for working surfaces and a 2px selected guide border. Selected guide padding compensates for the thicker border so the layout does not jump.

## Components

### Buttons

Primary and secondary actions share a minimum height of 48px, compact corners and semibold text. Primary actions use blue with warm-surface text and deepen on hover. Secondary actions use a warm surface, ink text and a control stroke, changing to blue wash on hover. Action links share these treatments. Underlined text buttons support contextual examples. Disabled buttons retain their label with reduced opacity and a disabled cursor.

Interactive elements use a visible blue focus outline (3px with a 4px offset). Preserve underlines on ordinary links.

### Inputs / Fields

Full-width text, password and select controls use warm surfaces, control strokes and blue carets. Keep explicit labels and adjacent help text. Invalid controls use Error Ink borders; failure notices use the error palette with a visible message.

### Topic Guides

Stacked, text-aligned option buttons have a strong title and smaller muted explanation. Selection uses blue wash, a thicker blue border, deep-blue title and `aria-pressed`; hover uses the same wash. The label is “Choose a Topic guide.” The written Topic determines Quiz coverage; switching guides keeps that text. Preserve this guidance-only meaning in labels and explanatory copy. Historical guidance exposes the required Reporting period field.

### Cards / Containers

Working surfaces are square, bounded and flat with a blue top rule. Saved examples use an editorial section marked by a magenta top rule. Evidence details use a fine border, modest rounding, a summary disclosure and readable quoted passages.

### Chips

Magenta-wash settings chips communicate Quiz facts. They are informational labels rather than filters.

### Answer Choices and Question Navigation

Answer rows keep native radios, comfortable padding and explicit option lettering. Selection adds a blue border and wash. Numbered Question buttons are 44px squares; answered state uses blue wash and current state adds an outline and heavier number. Preserve wrapping on narrow screens.

### Rules and Home Geometry

Rules use a spaced numbered list with citron circular markers. Home geometry is decorative and hidden from assistive technology. Its overlap and rotation belong to the editorial composition, outside controls.

## Do's and Don'ts

- **Do** retain blue and magenta with deliberate citron accents.
- **Do** keep display typography expressive and learning content easy to read.
- **Do** preserve native controls, visible focus, labels and reduced motion.
- **Do** let content wrap, stack and scroll when space is constrained.
- **Don't** add shadows or large rounded-card styling to flat working surfaces.
- **Don't** put decorative geometry inside Quiz controls or rely on color alone.
- **Don't** use decorative magenta for small body text.
