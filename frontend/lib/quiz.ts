import type { components } from "./api.generated";
export type Quiz = components["schemas"]["Quiz"];
export type GenerationSuccess = components["schemas"]["GenerationSuccess"];
export type GenerationFailure = components["schemas"]["GenerationFailure"];
export type GenerationRequest = components["schemas"]["GenerationRequest"];
export type Answers = Record<string, string>;
export type SavedExample = components["schemas"]["SavedExample"];
export type QuizOrigin =
  | { kind: "generated" }
  | ({ kind: "saved_example" } & Pick<SavedExample, "id" | "record_url">);
