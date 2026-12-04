import { getRun } from "workflow/api";
import { RunExpiredError, WorkflowRunNotFoundError } from "workflow/errors";
import { authorizedJob } from "@/lib/job-server";
import type { GenerationResult, JobProgress, JobStatus } from "@/lib/jobs";

export const maxDuration = 15;
export async function DELETE(
  request: Request,
  { params }: { params: Promise<{ id: string }> },
) {
  const { id } = await params;
  try {
    if (!authorizedJob(request, id))
      return Response.json(
        { message: "This generation link is unavailable or expired." },
        { status: 403 },
      );
    await getRun(id).cancel();
    return Response.json(
      { cancelled: true },
      { headers: { "Cache-Control": "no-store" } },
    );
  } catch (error) {
    if (RunExpiredError.is(error) || WorkflowRunNotFoundError.is(error))
      return Response.json(
        { message: "This generation is unavailable or expired." },
        { status: 410 },
      );
    return Response.json(
      { message: "Cancellation could not be confirmed." },
      { status: 503 },
    );
  }
}
export async function GET(
  request: Request,
  { params }: { params: Promise<{ id: string }> },
) {
  const { id } = await params;
  try {
    if (!authorizedJob(request, id))
      return Response.json(
        { message: "This generation link is unavailable or expired." },
        { status: 403 },
      );
    const run = getRun<GenerationResult>(id);
    const status = await run.status;
    const result: JobStatus = { status };
    if (status === "completed") result.result = await run.returnValue;
    else if (status === "failed" || status === "cancelled")
      result.result = {
        outcome: "provider_failure",
        message:
          "Generation stopped before its work could be confirmed. No automatic paid retry was made. Play a saved example, or explicitly start a new request.",
      };
    else {
      const stream = run.getReadable<JobProgress>({
        namespace: "progress",
        startIndex: -1,
      });
      try {
        if ((await stream.getTailIndex()) >= 0) {
          const reader = stream.getReader();
          try {
            const chunk = await reader.read();
            if (!chunk.done) result.progress = chunk.value;
          } finally {
            await reader.cancel();
          }
        } else await stream.cancel();
      } catch {
        /* Status remains available even if progress is delayed. */
      }
    }
    return Response.json(result, { headers: { "Cache-Control": "no-store" } });
  } catch (error) {
    if (RunExpiredError.is(error) || WorkflowRunNotFoundError.is(error))
      return Response.json(
        { message: "This generation is unavailable or expired." },
        { status: 410 },
      );
    return Response.json(
      {
        message:
          "We could not check generation. Your job is preserved; reconnect to check it again.",
      },
      { status: 503 },
    );
  }
}
