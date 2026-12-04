import type { GenerationFailure } from "./quiz";

export const failureTitles: Record<GenerationFailure["outcome"], string> = {
  access_denied: "Check your access code",
  evidence_shortfall: "More evidence needed",
  invalid_candidate: "Quiz withheld after quality checks",
  provider_failure: "Provider unavailable",
  credits_exhausted: "Generation budget unavailable",
  refused: "Request refused",
  incomplete_output: "Incomplete provider response",
  call_limit: "Generation call allowance reached",
  clarification: "Clarify your Topic",
  out_of_domain: "Choose a property Topic",
  offer_five: "Five supported Questions available",
  timeout: "Generation timed out",
};

export const evidenceTitles: Record<
  NonNullable<GenerationFailure["evidence_reason"]>,
  string
> = {
  missing_passages: "No usable Source passages",
  publication_date_unknown: "Source dates couldn’t be verified",
  publication_too_old: "Sources are too old for current markets",
  source_context: "Market context couldn’t be verified",
  insufficient_questions: "Not enough supported Questions",
};
