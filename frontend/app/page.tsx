"use client";

import { useEffect, useRef, useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import type {
  Answers,
  GenerationFailure,
  GenerationSuccess,
  GenerationRequest,
  Quiz,
} from "@/lib/quiz";
import { calculateScore } from "@/lib/score";
import { failureTitles } from "@/lib/generation";

type Session = {
  quiz: Quiz;
  answers: Answers;
  index: number;
  submitted: boolean;
};
const STORAGE_KEY = "99learn-session-v1";

function hasSelectedChoice(
  question: Quiz["questions"][number],
  answers: Answers,
) {
  return question.choices.some((choice) => choice.id === answers[question.id]);
}

export default function Page() {
  const [session, setSession] = useState<Session | null>(null);
  const [ready, setReady] = useState(false);
  const [code, setCode] = useState("");
  const [loading, setLoading] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [error, setError] = useState("");
  const [failureOutcome, setFailureOutcome] = useState<
    GenerationFailure["outcome"] | null
  >(null);
  const [refinementOpen, setRefinementOpen] = useState(false);
  const [refinement, setRefinement] = useState("");
  const refinementInput = useRef<HTMLInputElement>(null);
  const [storageNotice, setStorageNotice] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);
  const reducedMotion = useReducedMotion();

  useEffect(() => {
    try {
      const raw = sessionStorage.getItem(STORAGE_KEY);
      if (raw) {
        const saved = JSON.parse(raw) as Session;
        if (
          saved.quiz?.questions?.length === 5 &&
          Array.isArray(saved.quiz.sources) &&
          saved.answers &&
          Number.isInteger(saved.index) &&
          saved.index >= 0 &&
          saved.index < 5 &&
          typeof saved.submitted === "boolean" &&
          (!saved.submitted ||
            saved.quiz.questions.every((q) =>
              hasSelectedChoice(q, saved.answers),
            ))
        ) {
          setSession(saved);
        }
      }
    } catch {
      /* A missing or unreadable session starts a new Quiz. */
    }
    setReady(true);
  }, []);

  useEffect(() => {
    if (!ready) return;
    try {
      if (session) sessionStorage.setItem(STORAGE_KEY, JSON.stringify(session));
      else sessionStorage.removeItem(STORAGE_KEY);
    } catch {
      setStorageNotice(
        "Your browser could not save this session. Keep this tab open to finish your Quiz.",
      );
    }
  }, [session, ready]);

  useEffect(() => {
    if (session) heading.current?.focus();
  }, [session?.index, session?.submitted, Boolean(session)]);

  useEffect(() => {
    if (!loading) return;
    const started = Date.now();
    const interval = setInterval(
      () => setElapsed(Math.floor((Date.now() - started) / 1000)),
      1000,
    );
    return () => clearInterval(interval);
  }, [loading]);

  async function generate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setFailureOutcome(null);
    setElapsed(0);
    setLoading(true);
    try {
      const response = await fetch("/api/quizzes", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Demo-Code": code },
        body: JSON.stringify({
          topic:
            "Property valuation fundamentals: comparable sales, location and condition",
          count: 5,
          difficulty: "easy",
          refinement,
        } satisfies GenerationRequest),
        signal: AbortSignal.timeout(95_000),
      });
      const data = (await response.json()) as
        | GenerationSuccess
        | GenerationFailure;
      if (!response.ok || data.outcome !== "success") {
        if (data.outcome !== "success") setFailureOutcome(data.outcome);
        setError(
          data.outcome !== "success"
            ? data.message
            : "Generation failed. Please try again.",
        );
        return;
      }
      setSession({ quiz: data.quiz, answers: {}, index: 0, submitted: false });
      setCode("");
    } catch (cause) {
      const timedOut =
        cause instanceof DOMException &&
        (cause.name === "TimeoutError" || cause.name === "AbortError");
      if (timedOut) setFailureOutcome("timeout");
      setError(
        timedOut
          ? "Generation took too long. Your settings are preserved. Try again when ready."
          : "We couldn’t reach generation or its response was unreadable. Check your connection and retry; ask the demo owner if it continues.",
      );
    } finally {
      setLoading(false);
    }
  }

  const answered = session
    ? session.quiz.questions.filter((q) =>
        hasSelectedChoice(q, session.answers),
      ).length
    : 0;
  const question = session?.quiz.questions[session.index];

  return (
    <div className="app-shell">
      <header className="site-header flex items-center justify-between gap-4">
        <span className="wordmark">
          <span>99</span>Learn
          <span className="brand-dot" aria-hidden="true" />
        </span>
        <span className="header-note">
          Property knowledge, one Quiz at a time.
        </span>
      </header>
      <main id="main-content" className="main-content">
        {!ready ? (
          <p role="status">Opening your learning session…</p>
        ) : !session ? (
          <>
            <h1>Build your property knowledge.</h1>
            <p className="intro">
              A short Quiz. A clearer understanding. Learn the fundamentals,
              then explore the evidence behind every answer.
            </p>
            <section
              className="working-surface"
              aria-labelledby="topic-heading"
            >
              <h2 id="topic-heading">Property valuation fundamentals</h2>
              <p className="topic-description">
                Comparable sales, location and condition
              </p>
              <ul
                className="quiz-facts flex flex-wrap gap-3"
                aria-label="Quiz settings"
              >
                <li>5 Questions</li>
                <li>Easy</li>
                <li>English</li>
              </ul>
              <form onSubmit={generate} aria-busy={loading}>
                <button
                  className="secondary-button"
                  type="button"
                  disabled={loading}
                  aria-expanded={refinementOpen}
                  aria-controls="topic-refinement-fields"
                  onClick={() => {
                    setRefinementOpen(true);
                    requestAnimationFrame(() =>
                      refinementInput.current?.focus(),
                    );
                  }}
                >
                  Refine Topic
                </button>
                <div
                  id="topic-refinement-fields"
                  hidden={!refinementOpen}
                  className="refinement-fields"
                >
                  <label className="field-label" htmlFor="topic-refinement">
                    Topic refinement
                  </label>
                  <p id="refinement-help" className="field-help">
                    Narrow this Topic to a learning focus within property
                    valuation fundamentals. Keep enough scope for five
                    Questions.
                  </p>
                  <input
                    id="topic-refinement"
                    type="text"
                    ref={refinementInput}
                    value={refinement}
                    onChange={(event) => setRefinement(event.target.value)}
                    maxLength={300}
                    aria-describedby="refinement-help"
                    disabled={loading}
                  />
                </div>
                <label className="field-label" htmlFor="demo-code">
                  Demo access code
                </label>
                <p id="code-help" className="field-help">
                  Use the code provided by the demo owner to generate a new
                  Quiz.
                </p>
                <input
                  id="demo-code"
                  type="password"
                  value={code}
                  onChange={(event) => setCode(event.target.value)}
                  required
                  maxLength={200}
                  autoComplete="off"
                  aria-describedby="code-help"
                  disabled={loading}
                />
                {error && (
                  <div role="alert" className="error-message">
                    <p>
                      <strong>
                        {failureOutcome
                          ? (failureTitles[failureOutcome] ??
                            "Generation unavailable")
                          : "Connection problem"}
                      </strong>
                    </p>
                    <p>{error}</p>
                    <p>
                      Your Topic, five Questions and easy Difficulty are
                      preserved. Generation starts only when you submit.
                    </p>
                  </div>
                )}
                {loading && (
                  <div role="status" className="loading-state">
                    <p>Researching, generating and reviewing your Quiz…</p>
                    <p className="muted">
                      {elapsed}s elapsed. Generation has a 90-second limit.
                    </p>
                  </div>
                )}
                <button
                  className="primary-button"
                  disabled={loading || !code.trim()}
                  type="submit"
                >
                  {loading ? "Generating your Quiz…" : "Generate a Quiz"}
                </button>
              </form>
            </section>
            <p className="support-note">
              Answers are checked against retrieved Source passages. Model
              review can miss errors; you can inspect the evidence after you
              submit.
            </p>
          </>
        ) : session.submitted ? (
          <motion.div
            initial={reducedMotion ? false : { y: 6 }}
            animate={{ y: 0 }}
            transition={{ duration: reducedMotion ? 0 : 0.2 }}
          >
            <h1 ref={heading} tabIndex={-1}>
              Your Result
            </h1>
            <Result quiz={session.quiz} answers={session.answers} />
            <button
              className="primary-button"
              onClick={() => {
                setSession(null);
                setError("");
              }}
            >
              Start another Quiz
            </button>
          </motion.div>
        ) : question ? (
          <>
            <div className="quiz-topline flex items-center justify-between gap-4">
              <p>Property valuation fundamentals</p>
              <p className="muted">Easy · 5 Questions</p>
            </div>
            <div className="progress-row flex items-center justify-between gap-4">
              <p>Question {session.index + 1} of 5</p>
              <p>{answered} of 5 answered</p>
            </div>
            <progress
              value={answered}
              max={5}
              aria-label="Questions answered"
            />
            <section
              className="working-surface question-surface"
              aria-labelledby="question-heading"
            >
              <h1 id="question-heading" ref={heading} tabIndex={-1}>
                {question.text}
              </h1>
              <fieldset aria-labelledby="question-heading">
                {question.choices.map((choice) => (
                  <label
                    className={`choice ${session.answers[question.id] === choice.id ? "selected" : ""}`}
                    key={choice.id}
                  >
                    <input
                      type="radio"
                      name={question.id}
                      value={choice.id}
                      checked={session.answers[question.id] === choice.id}
                      onChange={() =>
                        setSession({
                          ...session,
                          answers: {
                            ...session.answers,
                            [question.id]: choice.id,
                          },
                        })
                      }
                    />
                    <span className="choice-letter" aria-hidden="true">
                      {choice.id}
                    </span>
                    <span>{choice.text}</span>
                  </label>
                ))}
              </fieldset>
              <div className="question-navigation flex items-center justify-between gap-3">
                <button
                  className="secondary-button"
                  disabled={session.index === 0}
                  onClick={() =>
                    setSession({ ...session, index: session.index - 1 })
                  }
                >
                  Previous
                </button>
                {session.index < 4 && (
                  <button
                    className="secondary-button"
                    onClick={() =>
                      setSession({ ...session, index: session.index + 1 })
                    }
                  >
                    Next Question
                  </button>
                )}
              </div>
            </section>
            <nav
              className="question-index flex flex-wrap gap-2"
              aria-label="Question navigation"
            >
              {session.quiz.questions.map((q, index) => (
                <button
                  key={q.id}
                  aria-label={`Question ${index + 1}, ${hasSelectedChoice(q, session.answers) ? "answered" : "unanswered"}`}
                  aria-current={session.index === index ? "step" : undefined}
                  className={
                    hasSelectedChoice(q, session.answers) ? "answered" : ""
                  }
                  onClick={() => setSession({ ...session, index })}
                >
                  {index + 1}
                </button>
              ))}
            </nav>
            <div className="submit-row flex items-center justify-between gap-4">
              <p id="submit-help" className="muted">
                {answered < 5
                  ? `Answer all 5 Questions to submit (${5 - answered} remaining).`
                  : "All Questions answered. Ready when you are."}
              </p>
              <button
                className="primary-button"
                disabled={answered !== 5}
                aria-describedby="submit-help"
                onClick={() => {
                  if (answered === 5)
                    setSession({ ...session, submitted: true });
                }}
              >
                Submit Quiz
              </button>
            </div>
          </>
        ) : null}
        {storageNotice && (
          <p role="status" className="support-note">
            {storageNotice}
          </p>
        )}
      </main>
      <footer className="site-footer flex flex-wrap justify-between gap-3">
        <span>Made for thoughtful self-study.</span>
        <span>Your Quiz stays in this browser session.</span>
      </footer>
    </div>
  );
}

function Result({ quiz, answers }: { quiz: Quiz; answers: Answers }) {
  const score = calculateScore(quiz.questions, answers);
  return (
    <>
      <div className="result-summary">
        <p className="score">
          <strong>
            {score.correct} / {score.total}
          </strong>{" "}
          correct <span>({score.percentage}%)</span>
        </p>
        <p className="muted">
          Each Question counts equally. Take your time reviewing the evidence.
        </p>
      </div>
      <p className="review-notice">{quiz.metadata.review_notice}</p>
      <ol className="results-list">
        {quiz.questions.map((question, index) => {
          const selected = question.choices.find(
            (c) => c.id === answers[question.id],
          );
          const correct = question.choices.find(
            (c) => c.id === question.correct_choice_id,
          );
          const isCorrect = selected?.id === correct?.id;
          return (
            <li key={question.id} className="result-question">
              <div className="result-label flex items-center justify-between gap-3">
                <span>Question {index + 1}</span>
                <span
                  className={isCorrect ? "correct-label" : "incorrect-label"}
                >
                  {isCorrect ? "Correct" : "Incorrect"}
                </span>
              </div>
              <h2>{question.text}</h2>
              <dl className="answer-review">
                <dt>Your selection</dt>
                <dd>
                  {selected?.id}. {selected?.text}
                </dd>
                <dt>Correct answer</dt>
                <dd>
                  {correct?.id}. {correct?.text}
                </dd>
              </dl>
              <p className="explanation">{question.explanation}</p>
              {question.citations.map((citation) => {
                const source = quiz.sources.find(
                  (s) => s.id === citation.source_id,
                );
                const passage = source?.passages.find(
                  (p) => p.id === citation.passage_id,
                );
                if (!source || !passage) return null;
                return (
                  <details
                    key={`${source.id}-${passage.id}`}
                    className="evidence"
                  >
                    <summary>Evidence from {source.title}</summary>
                    <blockquote>{passage.text}</blockquote>
                    <a href={source.url} target="_blank" rel="noreferrer">
                      Open Source: {source.title}
                      <span className="sr-only"> (opens in a new tab)</span>
                    </a>
                    <p className="date-metadata">
                      Publication date: {source.publication_date ?? "unknown"}
                      <br />
                      Retrieved:{" "}
                      <time dateTime={source.retrieved_at}>
                        {new Date(source.retrieved_at).toLocaleString("en-GB", {
                          dateStyle: "medium",
                          timeStyle: "short",
                          timeZone: "UTC",
                        })}{" "}
                        UTC
                      </time>
                    </p>
                    <p className="muted excerpt-note">
                      This is a retrieved excerpt; the full Source was not
                      inspected.
                    </p>
                  </details>
                );
              })}
            </li>
          );
        })}
      </ol>
    </>
  );
}
