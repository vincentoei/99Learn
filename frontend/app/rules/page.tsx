import Link from "next/link";
export default function Rules() {
  return (
    <div className="app-shell">
      <a className="skip-link" href="#main-content">
        Skip to main content
      </a>
      <header className="site-header flex items-center justify-between">
        <Link className="wordmark" href="/" aria-label="99Learn home">
          <span>99</span>Learn
          <span className="brand-dot" aria-hidden="true" />
        </Link>
      </header>
      <main
        className="main-content rules-content"
        id="main-content"
        tabIndex={-1}
      >
        <h1>
          A few rules.
          <br />
          <span className="accent-text">A lot to discover.</span>
        </h1>
        <p className="intro">
          A Quiz is a place to learn. Take your time, follow your curiosity, and
          check the evidence.
        </p>
        <ol className="rules-list">
          <li>
            <h2>Choose your starting point.</h2>
            <p>
              Play a saved example without a code or credits, or create a Quiz
              with the demo access code. Live generation uses the demo owner’s
              credits.
            </p>
          </li>
          <li>
            <h2>Give your Topic a clear focus.</h2>
            <p>
              General principles cover skills such as valuation or buyer
              objections, without a year. Current markets need a location.
              Historical learning needs a location, a period, and a Topic that
              names the dated figures or rules. Current markets use verified
              publications and Reporting periods within the last 90 days; the
              app finds those dates for you. Historical learning requires a year
              or period before generation.
            </p>
          </li>
          <li>
            <h2>One answer per Question.</h2>
            <p>
              Choose from four options. Move back and forth freely; your
              selections stay with you. Answer every Question before submitting.
              Every Question counts equally, with no time penalty.
            </p>
          </li>
          <li>
            <h2>Learn beyond the Score.</h2>
            <p>
              Your Result reveals the answers, explanations, and supporting
              Source passages. Model review can miss errors. Excerpts do not
              mean the full Source was inspected.
            </p>
          </li>
          <li>
            <h2>Keep what you learn.</h2>
            <p>
              Download your Quiz or Result as JSON, including the answer key.
              Your active attempt stays in this browser session; it has no
              account, shared history, or cross-device continuation.
            </p>
          </li>
        </ol>
        <p className="support-note">
          Generation may be withheld when evidence or quality checks fail.
          Editing is free; a new generation starts only when you submit. Saved
          examples remain available.
        </p>
        <div className="home-actions">
          <Link className="primary-button" href="/quiz">
            Start Quiz
          </Link>
          <Link className="secondary-button" href="/">
            Back to Home
          </Link>
        </div>
      </main>
    </div>
  );
}
