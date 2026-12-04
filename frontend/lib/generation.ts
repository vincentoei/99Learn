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
