import { getHookByToken, getRun, start } from "workflow/api";
import { HookConflictError } from "workflow/errors";
import { generationWorkflow } from "@/workflows/generation";
import {
  accessToken,
  backendOrigin,
  jobSecret,
  requestHash,
  startToken,
} from "@/lib/job-server";
import type { JobState } from "@/lib/jobs";

export const maxDuration = 30;
export async function POST(request: Request) {
  try {
    jobSecret();
    const text = await request.text();
    if (text.length > 4096)
      return Response.json(
        {
          outcome: "invalid_candidate",
          message: "The generation request is too long.",
        },
        { status: 422 },
      );
    const input = JSON.parse(text) as {
      idempotency_key?: string;
      request?: unknown;
    };
    if (
      !input.idempotency_key ||
      !/^[a-f0-9-]{36}$/i.test(input.idempotency_key) ||
      !input.request
    )
      return Response.json(
        {
          outcome: "invalid_candidate",
          message: "Start generation again from the Quiz form.",
        },
        { status: 422 },
      );
    // Authorize before creating any workflow or invoking a provider.
    const prepared = await fetch(
      `${backendOrigin()}/api/generation-jobs/prepare`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Demo-Code": request.headers.get("X-Demo-Code") ?? "",
        },
        body: JSON.stringify(input.request),
        signal: AbortSignal.timeout(10_000),
      },
    );
    if (!prepared.ok)
      return Response.json(await prepared.json(), { status: prepared.status });
    const state = (await prepared.json()) as JobState;
    const hash = requestHash(state.request);
    const token = startToken(input.idempotency_key);
    let id: string;
    try {
      const run = await start(generationWorkflow, [state], {
        hook: { token, minRetention: "1 day", metadata: { requestHash: hash } },
      });
      id = run.runId;
    } catch (error) {
      if (!HookConflictError.is(error)) throw error;
      const hook = await getHookByToken(token);
      const metadata = (await hook.metadata) as
        | { requestHash?: string }
        | undefined;
      if (metadata?.requestHash !== hash)
        return Response.json(
          {
            outcome: "invalid_candidate",
            message:
              "These settings differ from the saved generation request. Start a new request.",
          },
          { status: 409 },
        );
      id = hook.runId;
    }
    const created = (await getRun(id).createdAt).getTime();
    return Response.json(
      {
        id,
        token: accessToken(id, Math.floor(created / 1000) + 86400),
        created_at: created,
      },
      { status: 202, headers: { "Cache-Control": "no-store" } },
    );
  } catch {
    return Response.json(
      {
        outcome: "provider_failure",
        message:
          "We could not confirm that generation started. Your request is preserved. Reconnect using the same request; do not start another one.",
      },
      { status: 503 },
    );
  }
}
