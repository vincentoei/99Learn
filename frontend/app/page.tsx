import Link from "next/link";

export default function Home() {
  return (
    <div className="home-shell">
      <a className="skip-link" href="#home-content">
        Skip to main content
      </a>
      <header className="home-header">
        <span className="wordmark">
          <span>99</span>Learn
          <span className="brand-dot" aria-hidden="true" />
        </span>
      </header>
      <main id="home-content" className="home-main" tabIndex={-1}>
        <section className="home-hero" aria-labelledby="home-title">
          <div className="home-copy">
            <h1 id="home-title">
              Big property
              <br />
              ideas.
              <br />
              <span>Small Quizzes.</span>
            </h1>
            <p>
              Build your property knowledge, one question at a time. Make your
              choice. Find your answer. Explore the evidence.
            </p>
            <div className="home-actions">
              <Link className="primary-button" href="/quiz">
                Start Quiz <Arrow />
              </Link>
              <Link className="secondary-button" href="/rules">
                Read Rules
              </Link>
            </div>
          </div>
          <div className="learning-composition" aria-hidden="true">
            <div className="composition-circle" />
            <div className="composition-panel">
              <span>
                Stay
                <br />
                curious.
              </span>
              <svg viewBox="0 0 100 100">
                <path d="M18 50h64M50 18l32 32-32 32" />
              </svg>
            </div>
            <div className="composition-disc">?</div>
            <div className="composition-square" />
            <span className="composition-caption">
              THINK. CHOOSE. DISCOVER.
            </span>
          </div>
        </section>
      </main>
      <footer className="home-footer">
        <span>Made for 99 Group minds.</span>
        <span>Made with 💙 Vincent Oei</span>
      </footer>
    </div>
  );
}
function Arrow() {
  return (
    <svg
      aria-hidden="true"
      width="22"
      height="22"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
    >
      <path d="M4 12h15M13 5l7 7-7 7" />
    </svg>
  );
}
