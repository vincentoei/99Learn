import type { GenerationResult, JobState } from "../lib/jobs";
import { advanceGeneration } from "./generation-step";

export async function generationWorkflow(
  initial: JobState,
): Promise<GenerationResult> {
  "use workflow";
  let state = initial;
  // Five paid calls plus a final local validation pass at most.
  for (let index = 0; index < 6; index++) {
    state = await advanceGeneration(state);
    if (state.result) return state.result as GenerationResult;
  }
  return {
    outcome: "call_limit",
    message:
      "Generation reached its five-call allowance. No Quiz was published.",
  };
}
