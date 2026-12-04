import type { Answers, Quiz, QuizOrigin } from "./quiz";
import { calculateScore } from "./score";

export function downloadQuiz(
  quiz: Quiz,
  origin: QuizOrigin,
  attempt?: { selections: Answers; submitted_at: string | null },
) {
  const data = {
    schema_version: 1,
    kind: attempt ? "result" : "quiz",
    origin,
    quiz,
    ...(attempt
      ? {
          result: {
            selections: Object.fromEntries(
              quiz.questions.map((question) => [
                question.id,
                attempt.selections[question.id],
              ]),
            ),
            score: calculateScore(quiz.questions, attempt.selections),
            submitted_at: attempt.submitted_at,
          },
        }
      : {}),
  };
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, 2) + "\n"], {
      type: "application/json",
    }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = `99learn-${data.kind}.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
