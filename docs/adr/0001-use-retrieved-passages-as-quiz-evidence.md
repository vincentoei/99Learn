# Use retrieved passages as quiz evidence

99Learn separates research from quiz generation and uses retrieved source
passages as the evidence for answers; model-written research summaries do
not qualify as evidence. This costs additional calls and can reject requests
that a one-shot generator would answer, but makes citations, support checks,
and evaluation inspectable. Offer a quiz only when the requested number of
questions passes structural and evidence-support checks, with model review
treated as a fallible quality check rather than a correctness guarantee.
