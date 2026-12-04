import { FatalError, getWritable } from "workflow";
import type { JobProgress, JobState } from "../lib/jobs";
import { backendOrigin, jobSecret } from "../lib/job-server";

export async function advanceGeneration(state: JobState): Promise<JobState> {
  "use step";
  const writer = getWritable<JobProgress>({
    namespace: "progress",
  }).getWriter();
  try {
    await writer.write({
      stage: state.next_stage ?? "preparing",
      completed_calls: state.history?.length ?? 0,
    });
  } finally {
    writer.releaseLock();
  }
  try {
    const response = await fetch(
      `${backendOrigin()}/api/generation-jobs/advance`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Generation-Job-Secret": jobSecret(),
        },
        body: JSON.stringify(state),
        signal: AbortSignal.timeout(82_000),
      },
    );
    if (!response.ok)
      throw new FatalError(
        "Generation stopped because its saved work could not be confirmed. No automatic paid retry was made.",
      );
    return (await response.json()) as JobState;
  } catch (error) {
    if (error instanceof FatalError) throw error;
    throw new FatalError(
      "The generation service could not confirm this step. No automatic paid retry was made. You can play a saved example.",
    );
  }
}
// An uncertain paid operation must never be reissued by the queue.
advanceGeneration.maxRetries = 0;
