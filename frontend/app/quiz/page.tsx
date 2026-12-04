"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import type {
  Answers,
  GenerationFailure,
  GenerationSuccess,
  GenerationRequest,
  Quiz,
  QuizOrigin,
  SavedExample,
} from "@/lib/quiz";
import { calculateScore } from "@/lib/score";
import { failureTitles, evidenceTitles } from "@/lib/generation";
import { downloadQuiz } from "@/lib/exports";
import { useGenerationJobs } from "@/lib/use-generation-jobs";
import { jobStageLabels, type GenerationResult } from "@/lib/jobs";

type Session = {
  quiz: Quiz;
  answers: Answers;
  index: number;
  submitted: boolean;
  submittedAt?: string;
  origin?: QuizOrigin;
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
  const [acceptingOffer, setAcceptingOffer] = useState(false);
  const [exampleLoading, setExampleLoading] = useState(false);
  const [exampleError, setExampleError] = useState("");
  const [exampleId, setExampleId] = useState<SavedExample["id"]>(
    "valuation-fundamentals",
  );
  const [elapsed, setElapsed] = useState(0);
  const [error, setError] = useState("");
  const [evidenceReason, setEvidenceReason] =
    useState<GenerationFailure["evidence_reason"]>(null);
  const [failureOutcome, setFailureOutcome] = useState<
    GenerationFailure["outcome"] | null
  >(null);
  const [topic, setTopic] = useState(
    "Property valuation fundamentals: comparable sales, location and condition",
  );
  const [count, setCount] = useState<5 | 10>(5);
  const [difficulty, setDifficulty] = useState<"easy" | "medium" | "hard">(
    "easy",
  );
  const [geography, setGeography] = useState("");
  const [period, setPeriod] = useState("");
  const [learningMode, setLearningMode] = useState("principles");
  const modeInput = useRef<HTMLButtonElement>(null);
  const [offerToken, setOfferToken] = useState("");
  const geographyInput = useRef<HTMLInputElement>(null);
  const periodInput = useRef<HTMLInputElement>(null);
  const [clarificationField, setClarificationField] = useState<
    "geography" | "period" | "temporal_scope" | null
  >(null);
  const [refinementOpen, setRefinementOpen] = useState(false);
  const [refinement, setRefinement] = useState("");
  const refinementInput = useRef<HTMLInputElement>(null);
  const [storageNotice, setStorageNotice] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);
  const generationError = useRef<HTMLDivElement>(null);
  const savedError = useRef<HTMLParagraphElement>(null);
  const reducedMotion = useReducedMotion();

  function receiveGeneration(data: GenerationResult) {
    if (data.outcome !== "success") {
      setFailureOutcome(data.outcome);
      setEvidenceReason(data.evidence_reason ?? null);
      setOfferToken(data.offer_token ?? "");
      setClarificationField(data.clarification_field ?? null);
      setError(data.message);
      return;
    }
    setSession({
      quiz: data.quiz,
      answers: {},
      index: 0,
      submitted: false,
      origin: { kind: "generated" },
    });
    setCode("");
  }
  const jobs = useGenerationJobs({
    onResult: receiveGeneration,
    onBusy: setLoading,
    onError: setError,
  });
  useEffect(() => {
    jobs.setPaused(Boolean(session));
  }, [Boolean(session), jobs.setPaused]);
  useEffect(() => {
    const settings = jobs.pending?.request;
    if (!settings) return;
    setTopic(settings.topic ?? "");
    setCount(settings.count ?? 5);
    setDifficulty(settings.difficulty ?? "easy");
    setGeography(settings.geography ?? "");
    setPeriod(settings.period ?? "");
    setRefinement(settings.refinement ?? "");
    setLearningMode(
      settings.temporal_scope === "current"
        ? "current"
        : settings.temporal_scope === "historical"
          ? "historical"
          : "principles",
    );
  }, [jobs.pending?.key]);

  useEffect(() => {
    try {
      const raw = sessionStorage.getItem(STORAGE_KEY);
      if (raw) {
        const saved = JSON.parse(raw) as Session;
        if (
          [5, 10].includes(saved.quiz?.questions?.length) &&
          saved.quiz.context &&
          Array.isArray(saved.quiz.sources) &&
          saved.answers &&
          Number.isInteger(saved.index) &&
          saved.index >= 0 &&
          saved.index < saved.quiz.questions.length &&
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
    heading.current?.focus();
  }, [session?.index, session?.submitted, Boolean(session)]);

  useEffect(() => {
    if (!loading) return;
    const started = Date.now();
    const interval = setInterval(
      () =>
        setElapsed(
          Math.max(
            0,
            Math.floor(
              (Date.now() - (jobs.pending?.job?.created_at ?? started)) / 1000,
            ),
          ),
        ),
      1000,
    );
    return () => clearInterval(interval);
  }, [loading, jobs.pending?.job?.created_at]);

  useEffect(() => {
    setOfferToken("");
  }, [topic, count, difficulty, geography, period, refinement, learningMode]);

  useEffect(() => {
    if (!loading && failureOutcome === "clarification") {
      if (clarificationField === "temporal_scope") {
        modeInput.current?.focus();
        return;
      }
      if (clarificationField === "period") setLearningMode("historical");
      (clarificationField === "period"
        ? periodInput
        : geographyInput
      ).current?.focus();
      if (clarificationField === "period")
        requestAnimationFrame(() => periodInput.current?.focus());
    }
  }, [loading, failureOutcome, clarificationField]);

  useEffect(() => {
    if (!loading && error && failureOutcome !== "clarification") {
      generationError.current?.focus();
    }
  }, [loading, error, failureOutcome]);

  useEffect(() => {
    if (!exampleLoading && exampleError) savedError.current?.focus();
  }, [exampleLoading, exampleError]);

  async function generate(acceptFiveToken = "") {
    if (loading || exampleLoading) return;
    setError("");
    setFailureOutcome(null);
    setEvidenceReason(null);
    setElapsed(0);
    setAcceptingOffer(Boolean(acceptFiveToken));
    setLoading(true);
    try {
      const settings = {
        topic,
        count,
        difficulty,
        refinement,
        geography,
        temporal_scope:
          learningMode === "principles"
            ? "timeless"
            : learningMode === "current"
              ? "current"
              : "historical",
        period: learningMode === "historical" ? period : "",
        accept_five_token: acceptFiveToken,
      } satisfies GenerationRequest;

      if (jobs.enabled && !acceptFiveToken) {
        const failure = await jobs.start(settings, code);
        if (failure) receiveGeneration(failure);
        return;
      }
      const response = await fetch("/api/quizzes", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Demo-Code": code },
        body: JSON.stringify(settings),
        signal: AbortSignal.timeout(95_000),
      });
      receiveGeneration((await response.json()) as GenerationResult);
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

  async function playExample() {
    if (loading || exampleLoading) return;
    setExampleError("");
    setExampleLoading(true);
    try {
      const response = await fetch(`/api/examples/${exampleId}`, {
        signal: AbortSignal.timeout(15_000),
      });
      if (!response.ok) throw new Error("Example unavailable");
      const example = (await response.json()) as SavedExample;
      setSession({
        quiz: example.quiz,
        answers: {},
        index: 0,
        submitted: false,
        origin: {
          kind: "saved_example",
          id: example.id,
          record_url: example.record_url,
        },
      });
      setCode("");
    } catch {
      setExampleError(
        "The saved example could not be loaded or failed validation. Please try again; ask the demo owner if it continues.",
      );
    } finally {
      setExampleLoading(false);
    }
  }

  const answered = session
    ? session.quiz.questions.filter((q) =>
        hasSelectedChoice(q, session.answers),
      ).length
    : 0;
  const question = session?.quiz.questions[session.index];
  const total = session?.quiz.questions.length ?? 0;

  return (
    <div className="app-shell">
      <a className="skip-link" href="#main-content">
        Skip to main content
      </a>
      <header className="site-header flex items-center justify-between gap-4">
        <Link href="/" className="wordmark" aria-label="99Learn home">
          <span>99</span>Learn
          <span className="brand-dot" aria-hidden="true" />
        </Link>
        <Link className="header-note" href="/rules">
          Read Rules
        </Link>
      </header>
      <main id="main-content" className="main-content" tabIndex={-1}>
        {session && <SessionTools session={session} />}
        {!ready ? (
          <p role="status">Opening your learning session…</p>
        ) : !session ? (
          <>
            <h1 ref={heading} tabIndex={-1}>
              Follow your curiosity.
            </h1>
            <p className="intro">
              A short Quiz. A clearer understanding. Learn the fundamentals,
              then explore the evidence behind every answer.
            </p>
            <div className="setup-layout">
              <section className="saved-entry" aria-labelledby="saved-heading">
                <h2 id="saved-heading" tabIndex={-1}>
                  Try a saved example
                </h2>
                <p className="topic-description">
                  Choose a real generated Quiz on property skills. No access
                  code or generation credits needed. Original evidence and dates
                  are retained; content is not refreshed.
                </p>
                <label className="field-label mt-3 mb-1" htmlFor="saved-quiz">
                  Saved Quiz
                </label>
                <select
                  id="saved-quiz"
                  value={exampleId}
                  disabled={loading || exampleLoading}
                  onChange={(event) =>
                    setExampleId(event.target.value as SavedExample["id"])
                  }
                >
                  <option value="valuation-fundamentals">
                    Valuation fundamentals
                  </option>
                  <option value="professional-skills">
                    Valuation principles — second Quiz
                  </option>
                  <option value="buyer-objections">
                    Handling buyer objections
                  </option>
                </select>
                <button
                  className="secondary-button"
                  disabled={loading || exampleLoading}
                  onClick={() => void playExample()}
                >
                  {exampleLoading
                    ? "Opening saved example…"
                    : "Play saved example"}
                </button>
                {exampleLoading && <p role="status">Loading the saved Quiz…</p>}
                {exampleError && (
                  <p
                    ref={savedError}
                    tabIndex={-1}
                    role="alert"
                    className="error-message"
                  >
                    {exampleError}
                  </p>
                )}
              </section>
              <section
                className="working-surface"
                aria-labelledby="topic-heading"
              >
                <h2 id="topic-heading">Choose your property Topic</h2>
                <p className="topic-description">
                  Explore property skills, market facts or local rules. Live
                  generation uses the demo owner’s credits and access code.
                </p>
                <ul
                  className="quiz-facts flex flex-wrap gap-3"
                  aria-label="Quiz settings"
                >
                  <li>{count} Questions</li>
                  <li>{difficulty[0].toUpperCase() + difficulty.slice(1)}</li>
                  <li>English</li>
                </ul>
                <form
                  onSubmit={(event) => {
                    event.preventDefault();
                    void generate();
                  }}
                >
                  {jobs.enabled && (
                    <p className="field-help">
                      Your Quiz can take up to three minutes. You can reload
                      this tab and reconnect while it is prepared.
                    </p>
                  )}
                  <fieldset disabled={Boolean(jobs.pending)}>
                    <fieldset className="learning-modes">
                      <legend className="field-label">
                        Choose a learning mode
                      </legend>
                      <p className="field-help">
                        Choose general skills, recent figures or a specific past
                        period. Your Topic must match this mode. Switching modes
                        keeps your Topic text.
                      </p>
                      <div className="mode-options">
                        {[
                          [
                            "principles",
                            "General principles",
                            "Valuation methods, buyer objections, professional skills. No year needed.",
                          ],
                          [
                            "current",
                            "Current markets",
                            "Recent market figures in a specific place. No year needed; we check Source dates.",
                          ],
                          [
                            "historical",
                            "Historical learning",
                            "Market figures or dated rules for a specific place and period.",
                          ],
                        ].map(([value, title, detail]) => (
                          <button
                            key={value}
                            type="button"
                            disabled={loading}
                            aria-pressed={learningMode === value}
                            ref={value === "principles" ? modeInput : undefined}
                            aria-describedby={
                              clarificationField === "temporal_scope" &&
                              failureOutcome === "clarification"
                                ? "generation-error"
                                : undefined
                            }
                            className="mode-option"
                            onClick={() => {
                              setLearningMode(value);
                              setOfferToken("");
                              if (value !== "historical") setPeriod("");
                            }}
                          >
                            <strong>{title}</strong>
                            <span>{detail}</span>
                          </button>
                        ))}
                      </div>
                    </fieldset>
                    {learningMode === "current" && (
                      <p className="field-help">
                        We find the Reporting period for you. Current markets
                        require a verified Publication date and Reporting period
                        within the last 90 days. Missing Source dates can
                        prevent generation even when your inputs are complete.
                      </p>
                    )}
                    <div className="topic-starter">
                      <p className="field-label">
                        {learningMode === "principles"
                          ? "Start with a skill or principle"
                          : learningMode === "current"
                            ? "Name a market and a location"
                            : "Name the dated facts you want to learn"}
                      </p>
                      <p className="field-help">
                        {learningMode === "principles"
                          ? "For example: how comparable sales, location and condition affect valuation. Leave dates out of general principles."
                          : learningMode === "current"
                            ? "For example: current Singapore private residential prices. A recent publication alone does not make old figures current."
                            : "For example: Singapore private residential price index in Q1 2020. A year alone does not give general valuation principles a historical focus."}
                      </p>
                      <button
                        className="text-button"
                        type="button"
                        disabled={loading}
                        onClick={() => {
                          setTopic(
                            learningMode === "principles"
                              ? "Property valuation fundamentals: comparable sales, location and condition"
                              : learningMode === "current"
                                ? "Current Singapore private residential prices"
                                : "Singapore private residential price index in Q1 2020",
                          );
                          if (learningMode !== "principles")
                            setGeography("Singapore");
                          if (learningMode === "historical")
                            setPeriod("Q1 2020");
                        }}
                      >
                        Use this Topic
                      </button>
                    </div>
                    <label className="field-label" htmlFor="property-topic">
                      Property Topic
                    </label>
                    <p id="topic-help" className="field-help">
                      For example: Singapore housing prices in Q1 2020, handling
                      buyer objections, or property valuation fundamentals.
                      Include a location for markets and local rules.
                    </p>
                    <input
                      id="property-topic"
                      aria-describedby="topic-help"
                      type="text"
                      value={topic}
                      required
                      minLength={3}
                      maxLength={300}
                      disabled={loading}
                      onChange={(event) => setTopic(event.target.value)}
                    />
                    <div className="settings-row">
                      <div>
                        <label className="field-label" htmlFor="question-count">
                          Question count
                        </label>
                        <select
                          id="question-count"
                          value={count}
                          disabled={loading}
                          onChange={(event) =>
                            setCount(event.target.value === "10" ? 10 : 5)
                          }
                        >
                          <option value="5">5 Questions</option>
                          <option value="10">10 Questions</option>
                        </select>
                      </div>
                      <div>
                        <label className="field-label" htmlFor="difficulty">
                          Difficulty
                        </label>
                        <select
                          id="difficulty"
                          value={difficulty}
                          disabled={loading}
                          onChange={(event) =>
                            setDifficulty(
                              event.target.value as typeof difficulty,
                            )
                          }
                        >
                          <option value="easy">Easy</option>
                          <option value="medium">Medium</option>
                          <option value="hard">Hard</option>
                        </select>
                      </div>
                    </div>
                    <p className="field-help">
                      Easy: identify facts. Medium: interpret or compare. Hard:
                      apply a principle in a short scenario.
                    </p>
                    <label className="field-label" htmlFor="geography">
                      Geography or jurisdiction
                    </label>
                    <p id="geography-help" className="field-help">
                      Required for markets and local rules. Include a country,
                      city or jurisdiction in your Topic or here.
                    </p>
                    <input
                      id="geography"
                      ref={geographyInput}
                      type="text"
                      value={geography}
                      maxLength={120}
                      disabled={loading}
                      aria-describedby={
                        failureOutcome === "clarification" &&
                        clarificationField === "geography"
                          ? "geography-help generation-error"
                          : "geography-help"
                      }
                      aria-invalid={
                        (failureOutcome === "clarification" &&
                          clarificationField === "geography") ||
                        undefined
                      }
                      onChange={(event) => setGeography(event.target.value)}
                    />
                    <div hidden={learningMode !== "historical"}>
                      <label
                        className="field-label spaced-label"
                        htmlFor="period"
                      >
                        Reporting period (required)
                      </label>
                      <p id="period-help" className="field-help">
                        Enter the period for the market figures or dated rules
                        named in your Topic, such as 2021 or Q1 2020. For
                        general skills, choose General principles above.
                      </p>
                      <input
                        id="period"
                        ref={periodInput}
                        required={learningMode === "historical"}
                        pattern={
                          learningMode === "historical"
                            ? ".*\\b[0-9]{4}\\b.*"
                            : undefined
                        }
                        title="Enter a year or period, such as 2021 or Q1 2020."
                        type="text"
                        value={period}
                        maxLength={120}
                        disabled={loading}
                        aria-describedby={
                          failureOutcome === "clarification" &&
                          clarificationField === "period"
                            ? "period-help generation-error"
                            : "period-help"
                        }
                        aria-invalid={
                          (failureOutcome === "clarification" &&
                            clarificationField === "period") ||
                          undefined
                        }
                        onChange={(event) => setPeriod(event.target.value)}
                      />
                    </div>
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
                        Narrow your Topic to a learning focus. Keep enough scope
                        for at least five distinct Questions.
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
                  </fieldset>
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
                    required={!jobs.pending?.job}
                    maxLength={200}
                    autoComplete="off"
                    aria-describedby={
                      failureOutcome === "access_denied"
                        ? "code-help generation-error"
                        : "code-help"
                    }
                    aria-invalid={
                      failureOutcome === "access_denied" || undefined
                    }
                    disabled={loading}
                  />
                  {error && (
                    <div
                      id="generation-error"
                      ref={generationError}
                      tabIndex={-1}
                      role="alert"
                      className="error-message"
                    >
                      <p>
                        <strong>
                          {evidenceReason
                            ? evidenceTitles[evidenceReason]
                            : failureOutcome
                              ? (failureTitles[failureOutcome] ??
                                "Generation unavailable")
                              : "Connection problem"}
                        </strong>
                      </p>
                      <p>{error}</p>
                      <p>
                        {jobs.pending
                          ? "Your saved request is preserved. Reconnecting checks the same generation job."
                          : "Your Topic and settings are preserved. Generation starts only when you submit."}
                      </p>
                      <p>
                        <a href="#saved-heading">Play the saved example</a>{" "}
                        without a code or credits while generation is
                        unavailable.
                      </p>
                    </div>
                  )}
                  {offerToken && (
                    <button
                      type="button"
                      className="primary-button"
                      disabled={loading}
                      onClick={() => void generate(offerToken)}
                    >
                      Accept five Questions
                    </button>
                  )}
                  {loading && (
                    <div className="loading-state">
                      <p role="status">
                        {acceptingOffer
                          ? "Opening your five supported Questions…"
                          : jobs.enabled
                            ? (jobStageLabels[
                                jobs.progress?.stage ?? "preparing"
                              ] ?? "Preparing your Quiz…")
                            : "Researching, generating and reviewing your Quiz…"}
                      </p>
                      <p className="muted" aria-live="off">
                        {elapsed}s elapsed.{" "}
                        {jobs.enabled
                          ? "Generation has a three-minute limit. You can reload this tab without restarting it."
                          : "Generation has a 90-second limit; connection handling can take a few seconds longer."}
                      </p>
                    </div>
                  )}
                  <button
                    className="primary-button"
                    disabled={
                      loading ||
                      exampleLoading ||
                      (!code.trim() && !jobs.pending?.job)
                    }
                    type="submit"
                  >
                    {loading
                      ? "Generating your Quiz…"
                      : jobs.pending
                        ? "Reconnect generation"
                        : "Generate a Quiz"}
                  </button>
                  {jobs.pending?.job && (
                    <>
                      <button
                        className="secondary-button"
                        type="button"
                        onClick={() => void jobs.cancel()}
                      >
                        Cancel generation
                      </button>
                      <p className="field-help">
                        Cancellation stops future steps. A provider call already
                        in progress may still use credits.
                      </p>
                    </>
                  )}
                </form>
              </section>
            </div>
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
            <Result
              quiz={session.quiz}
              answers={session.answers}
              saved={session.origin?.kind === "saved_example"}
            />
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
              <ContextSummary
                quiz={session.quiz}
                saved={session.origin?.kind === "saved_example"}
              />
            </div>
            <div className="progress-row flex items-center justify-between gap-4">
              <p>
                Question {session.index + 1} of {total}
              </p>
              <p>
                {answered} of {total} answered
              </p>
            </div>
            <progress
              value={answered}
              max={total}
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
                {session.index < total - 1 && (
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
              <p id="submit-help" role="status" className="muted">
                {answered < total
                  ? `Answer all ${total} Questions to submit (${total - answered} remaining).`
                  : "All Questions answered. Ready when you are."}
              </p>
              <button
                className="primary-button"
                disabled={answered !== total}
                aria-describedby="submit-help"
                onClick={() => {
                  if (answered === total)
                    setSession({
                      ...session,
                      submitted: true,
                      submittedAt: new Date().toISOString(),
                    });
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
        <span>Tip: Your Quiz stays in this browser session.</span>
      </footer>
    </div>
  );
}

function SessionTools({ session }: { session: Session }) {
  const origin = session.origin ?? { kind: "generated" as const };
  return (
    <div className="session-tools">
      {origin.kind === "saved_example" && (
        <div aria-label="Saved example context" className="saved-context">
          <p>
            <strong>Saved example</strong> · Generated{" "}
            <time dateTime={session.quiz.metadata.generated_at}>
              {new Date(session.quiz.metadata.generated_at).toLocaleString(
                "en-GB",
                { dateStyle: "medium", timeStyle: "short", timeZone: "UTC" },
              )}{" "}
              UTC
            </time>
          </p>
          <p>
            Original evidence and dates; not refreshed or presented as current.{" "}
            <a href={origin.record_url} target="_blank" rel="noreferrer">
              Inspect generation record
            </a>
            .
          </p>
        </div>
      )}
      <div className="download-actions flex flex-wrap gap-3">
        <button
          className="secondary-button"
          onClick={() => downloadQuiz(session.quiz, origin)}
        >
          Download Quiz JSON
        </button>
        {session.submitted && (
          <button
            className="secondary-button"
            onClick={() =>
              downloadQuiz(session.quiz, origin, {
                selections: session.answers,
                submitted_at: session.submittedAt ?? null,
              })
            }
          >
            Download Result JSON
          </button>
        )}
      </div>
      <p className="field-help">
        Downloads keep a local copy, including the answer key, explanations and
        evidence. Your session stays in this tab; no accounts, shared Quiz
        links, server history or cross-device continuation.
      </p>
    </div>
  );
}

function Result({
  quiz,
  answers,
  saved,
}: {
  quiz: Quiz;
  answers: Answers;
  saved: boolean;
}) {
  const score = calculateScore(quiz.questions, answers);
  return (
    <>
      <ContextSummary quiz={quiz} saved={saved} />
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
                      {source.publication_date_evidence && (
                        <>
                          <br />
                          Publication date evidence:{" "}
                          {source.publication_date_evidence.kind ===
                          "provider_metadata"
                            ? "search metadata"
                            : source.publication_date_evidence.kind ===
                                "passage"
                              ? "Source passage"
                              : source.publication_date_evidence.kind ===
                                  "page_header"
                                ? "Source release header"
                                : "Source page metadata"}
                          {" — "}
                          {source.publication_date_evidence.value}
                        </>
                      )}
                      <br />
                      Reporting period:{" "}
                      {source.context?.reporting_period ?? "unknown"}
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
                    {source.context && (
                      <p className="date-metadata">
                        Publisher: {source.context.publisher} (
                        {source.context.authority})<br />
                        Scope:{" "}
                        {[
                          source.context.geography,
                          source.context.segment,
                          source.context.metric,
                        ]
                          .filter(Boolean)
                          .join(" · ") || "Timeless skills"}
                        <br />
                        Suitability assessment:{" "}
                        {source.context.suitability_note}
                      </p>
                    )}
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

function ContextSummary({
  quiz,
  saved = false,
}: {
  quiz: Quiz;
  saved?: boolean;
}) {
  return (
    <div aria-label="Topic context" className="topic-context">
      <p>{quiz.topic}</p>
      <p className="muted">
        {quiz.difficulty[0].toUpperCase() + quiz.difficulty.slice(1)} ·{" "}
        {quiz.count} Questions
        {quiz.requested_count !== quiz.count
          ? ` (requested ${quiz.requested_count}; accepted ${quiz.count})`
          : ""}{" "}
        · English
      </p>
      <p className="muted">
        {quiz.context.geography ?? "General property principles"} ·{" "}
        {quiz.context.temporal_scope === "historical"
          ? `Historical: ${quiz.context.requested_period}`
          : quiz.context.temporal_scope === "current"
            ? saved
              ? "Market evidence at generation (90-day publication window then)"
              : "Current market evidence (90-day publication window)"
            : "Timeless skills"}
      </p>
      {quiz.context.refinement && (
        <p className="muted">Focus: {quiz.context.refinement}</p>
      )}
    </div>
  );
}
