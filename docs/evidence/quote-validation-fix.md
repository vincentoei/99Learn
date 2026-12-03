# Fix false quote rejection caused by PDF line wrapping

The user reported two hosted attempts rejected with:
“The generated Quiz failed structural or evidence checks and was withheld.”
A fresh real provider capture reproduced the same failure. The user's original
responses did not retain candidate details, so their exact failed checks cannot
be retrospectively inspected.

## Deterministic reproduction

Command:

```bash
uv run --no-env-file --directory backend python -m pytest tests/test_generation_replay.py -q
```

Before the fix: **1 failed in 0.18s**, HTTP 422 with the user's exact error.
After the fix: **1 passed in 0.16s**, HTTP 200 with five Questions.
The replay substitutes only OpenRouter's HTTP boundary. Research and generation
come from the [real captured responses](../../backend/tests/data/returned-passages.json).
The replay's positive review is synthetic; this test is not live review evidence.

The failure was also minimised to a single space replaced by a newline in a
synthetic Source passage, through the same public generation API. The provider's
Question and quote remain unchanged. LF, CRLF, tab and nonbreaking-space versions
all reproduced the false rejection before the fix and pass afterward.

## Diagnosis

Ranked hypotheses were: quotation whitespace/typography differences, wrong
Source/passage references, or invalid Question shape/identifiers. Inspection of
the captured failing response ruled out the latter two: strict schema validation,
five unique q1–q5 identifiers, distinct Question wording and every evidence
reference were valid. Questions q1 and q4 each quoted identical wording but
collapsed PDF line-wrap whitespace. Both matched only after whitespace folding.
For example, the retained text contained `as \nevidence`; the model used
`as evidence`. Literal substring comparison incorrectly rejected that formatting
difference as unsupported evidence.

## Fix and boundaries

Within each already-retained, continuous passage, matching now permits whitespace
runs to vary. Every other character remains literal: no case folding, punctuation
replacement, fuzzy words, inferred evidence, or joining of separate passages.
The returned Citation quote is replaced with the original verbatim substring
found in that passage. The retained Source/passages and stable IDs are unchanged.
Independent model review receives those verbatim Citations and must still approve
all Questions. No retry/repair loop, extra model call, or prompt change was added.

Public failures now carry an optional safe `validation_check` category identifying
schema, identifiers, wording, evidence reference/quote or review rejection. The
category contains no Question text, quotes, credentials or raw provider errors.
The OpenAPI and TypeScript contracts were regenerated together.

Regression checks cover unchanged words and punctuation, preserved word boundaries,
nonexistent references, and quote attempts spanning excerpt gaps. These continue
to be rejected. The captured failing replay succeeds without weakening those gates.

## Validation and observations

- 44 API tests passed, including the actual-provider replay and minimal whitespace cases.
- Four independent Score tests and four browser tests passed (latest browser run 9.6s).
- Python strict typecheck, TypeScript route generation/typecheck and Ruff passed.
- No temporary debug logs were added. The probe can now choose an output path and
  retain credential-free provider responses for future deterministic replays.
- Existing historical integration artifacts were preserved; diagnostic attempts
  below have separate filenames. Fixture review is distinguished from live review.

| Real local attempt | Outcome | Elapsed | Notes |
|---|---|---:|---|
| [Before 1](generation-rejection-before-1.json) | Success | 10.887s | Confirms intermittent behavior; original validator |
| [Before 2](generation-rejection-before-2.json) | Invalid candidate | 10.304s | Contains the two whitespace-only mismatches; original validator |
| [After 1](generation-rejection-after-1.json) | Success | 11.853s | Fresh provider research/generation/positive review with corrected validator |

These observations are not a reliability estimate. The exact failure was captured
and replayed deterministically; the fix is based on that cause, not on a lucky
manual retry. Hosted verification follows deployment of this commit.
