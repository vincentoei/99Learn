import type { components } from "./api.generated";
import type {
  GenerationFailure,
  GenerationRequest,
  GenerationSuccess,
} from "./quiz";

export type JobState = components["schemas"]["JobState-Output"];
export type GenerationResult = GenerationFailure | GenerationSuccess;
export type JobProgress = { stage: string; completed_calls: number };
export type PendingJob = {
  id: string;
  token: string;
  request: GenerationRequest;
  created_at: number;
};
export type JobStatus = {
  status: "pending" | "running" | "completed" | "failed" | "cancelled";
  progress?: JobProgress;
  result?: GenerationResult;
};
export const jobStageLabels: Record<string, string> = {
  preparing: "Checking your Topic and preparing research…",
  scope: "Checking your Topic…",
  research: "Finding Source evidence…",
  generation: "Writing your Questions…",
  review: "Reviewing answers and evidence…",
  repair: "Revising Questions for review…",
  re_review: "Reviewing the revised Questions…",
  complete: "Finishing your Quiz…",
};
