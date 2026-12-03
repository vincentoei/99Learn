import { describe, expect, it } from "vitest";
import { calculateScore } from "../lib/score";

const questions = [
  { id: "q1", correct_choice_id: "B" },
  { id: "q2", correct_choice_id: "D" },
  { id: "q3", correct_choice_id: "A" },
  { id: "q4", correct_choice_id: "C" },
  { id: "q5", correct_choice_id: "B" },
];
describe("equal-weight Score without time penalties", () => {
  it("scores five correct answers as 100%", () => {
    expect(
      calculateScore(questions, {
        q1: "B",
        q2: "D",
        q3: "A",
        q4: "C",
        q5: "B",
      }),
    ).toEqual({ correct: 5, total: 5, percentage: 100 });
  });
  it("scores no correct answers as zero", () => {
    expect(
      calculateScore(questions, {
        q1: "A",
        q2: "A",
        q3: "B",
        q4: "A",
        q5: "A",
      }),
    ).toEqual({ correct: 0, total: 5, percentage: 0 });
  });
  it("scores a hand-worked mixed attempt as 3/5, 60%", () => {
    expect(
      calculateScore(questions, {
        q1: "B",
        q2: "A",
        q3: "A",
        q4: "A",
        q5: "B",
      }),
    ).toEqual({ correct: 3, total: 5, percentage: 60 });
  });
  it("rejects incomplete attempts", () => {
    expect(() => calculateScore(questions, { q1: "B" })).toThrow(
      "Answer every Question",
    );
  });
});
