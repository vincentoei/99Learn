import type { Answers } from "./quiz";

export function calculateScore(
  questions: readonly { id: string; correct_choice_id: string }[],
  answers: Answers,
) {
  if (
    !questions.length ||
    questions.some((question) => !answers[question.id])
  ) {
    throw new Error("Answer every Question before submitting.");
  }
  const correct = questions.filter(
    (question) => answers[question.id] === question.correct_choice_id,
  ).length;
  return {
    correct,
    total: questions.length,
    percentage: Math.round((correct / questions.length) * 100),
  };
}
