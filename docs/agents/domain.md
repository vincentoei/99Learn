# Domain docs

## Before exploring

Read root `GLOSSARY.md` and ADRs in `docs/adr/` relevant to the work.

If these files are absent, proceed silently. Domain modeling creates
them when terminology or decisions are resolved.

## Layout

99Learn uses one domain context, shared across frontend and backend:

- `GLOSSARY.md`: project terminology.
- `docs/adr/NNNN-title.md`: architecture decision records.

## Vocabulary and decisions

Use glossary terms consistently in issues, code, tests, and proposals.

If a necessary concept is missing, reconsider the term or identify
the gap for domain modeling.

When proposing a change that conflicts with an ADR, identify the ADR
and explain why the decision should be reconsidered.
