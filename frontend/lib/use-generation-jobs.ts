"use client";

import { useEffect, useRef, useState } from "react";
import type { GenerationFailure, GenerationRequest } from "./quiz";
import type {
  GenerationResult,
  JobProgress,
  JobStatus,
  PendingJob,
} from "./jobs";

const STORAGE_KEY = "99learn-generation-job-v1";
type Submission = { key: string; request: GenerationRequest; job?: PendingJob };
type Callbacks = {
  onResult: (result: GenerationResult) => void;
  onBusy: (busy: boolean) => void;
  onError: (message: string) => void;
};

export function useGenerationJobs(callbacks: Callbacks) {
  const latest = useRef(callbacks);
  latest.current = callbacks;
  const [enabled, setEnabled] = useState(false);
  const [pending, setPending] = useState<Submission | null>(null);
  const [progress, setProgress] = useState<JobProgress | null>(null);
  const [reconnect, setReconnect] = useState(0);
  const [paused, setPaused] = useState(false);

  function save(submission: Submission | null) {
    if (submission)
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(submission));
    else sessionStorage.removeItem(STORAGE_KEY);
    setPending(submission);
  }

  useEffect(() => {
    let restored: Submission | null = null;
    try {
      const raw = sessionStorage.getItem(STORAGE_KEY);
      if (raw) {
        const value = JSON.parse(raw) as Submission;
        if (
          typeof value.key === "string" &&
          value.request?.topic &&
          (!value.job ||
            (typeof value.job.id === "string" &&
              typeof value.job.token === "string"))
        )
          restored = value;
      }
    } catch {
      /* An unreadable record cannot start a provider request. */
    }
    setEnabled(
      new URLSearchParams(location.search).get("generation") === "durable" ||
        Boolean(restored),
    );
    if (restored) {
      setPending(restored);
      if (!restored.job)
        latest.current.onError(
          "A generation request was saved before its start could be confirmed. Enter your access code and reconnect; the same request will be reused.",
        );
    }
  }, []);

  useEffect(() => {
    if (!enabled || !pending?.job || paused) return;
    const job = pending.job;
    const controller = new AbortController();
    let stopped = false;
    latest.current.onBusy(true);
    async function poll() {
      try {
        while (!stopped) {
          const response = await fetch(`/api/generation-jobs/${job.id}`, {
            headers: { Authorization: `Bearer ${job.token}` },
            cache: "no-store",
            signal: AbortSignal.any([
              controller.signal,
              AbortSignal.timeout(12_000),
            ]),
          });
          if (
            response.status === 403 ||
            response.status === 404 ||
            response.status === 410
          ) {
            save(null);
            latest.current.onBusy(false);
            latest.current.onResult({
              outcome: "provider_failure",
              message:
                "This saved generation is unavailable or expired. Your settings are preserved. You can explicitly start a new request or play a saved example.",
            });
            return;
          }
          if (!response.ok) throw new Error("Job status unavailable");
          const status = (await response.json()) as JobStatus;
          if (stopped) return;
          if (status.progress) setProgress(status.progress);
          if (status.result) {
            save(null);
            latest.current.onBusy(false);
            latest.current.onResult(status.result);
            return;
          }
          await new Promise((resolve) => setTimeout(resolve, 1500));
        }
      } catch {
        if (!stopped) {
          latest.current.onBusy(false);
          latest.current.onError(
            "We lost the progress connection. Your generation job is saved. Reconnect to check it without starting another generation.",
          );
        }
      }
    }
    void poll();
    return () => {
      stopped = true;
      controller.abort();
    };
  }, [enabled, pending?.job?.id, pending?.job?.token, reconnect, paused]);

  async function start(
    request: GenerationRequest,
    code: string,
  ): Promise<GenerationFailure | null> {
    if (pending?.job) {
      setReconnect((value) => value + 1);
      return null;
    }
    const submission = pending ?? { key: crypto.randomUUID(), request };
    const wasUnconfirmed = Boolean(pending);
    try {
      save(submission);
      const response = await fetch("/api/generation-jobs", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Demo-Code": code },
        body: JSON.stringify({
          idempotency_key: submission.key,
          request: submission.request,
        }),
        signal: AbortSignal.timeout(25_000),
      });
      if (!response.ok) {
        const failure = (await response.json()) as GenerationFailure;
        // An admission outage has an unknown outcome: keep the same key.
        if (response.status < 500 && !wasUnconfirmed) save(null);
        return failure;
      }
      const admitted = (await response.json()) as Pick<
        PendingJob,
        "id" | "token" | "created_at"
      >;
      save({
        ...submission,
        job: { ...admitted, request: submission.request },
      });
      return null;
    } catch {
      return {
        outcome: "provider_failure",
        message:
          "We could not confirm that generation started. Your request is saved. Reconnect using the same request to avoid starting a duplicate.",
      };
    }
  }
  async function cancel() {
    if (!pending?.job) return;
    try {
      const response = await fetch(`/api/generation-jobs/${pending.job.id}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${pending.job.token}` },
      });
      if (!response.ok) {
        latest.current.onError(
          "Cancellation could not be confirmed. Your job is preserved; reconnect to check it.",
        );
        return;
      }
      save(null);
      latest.current.onBusy(false);
    } catch {
      latest.current.onError(
        "Cancellation could not be confirmed. Your job is preserved; reconnect to check it.",
      );
    }
  }
  return { enabled, pending, progress, start, cancel, setPaused };
}
