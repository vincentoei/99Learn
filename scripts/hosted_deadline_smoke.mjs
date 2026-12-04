// Controlled hosted verification only. The stage contains a disposable code;
// no real provider key is read, sent or recorded.
// node scripts/hosted_deadline_smoke.mjs /tmp/<prepared-stage>
import assert from "node:assert/strict";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";

const require = createRequire(
  new URL("../frontend/package.json", import.meta.url),
);
const { chromium } = require("playwright");
const stage = resolve(process.argv[2]);
const code = readFileSync(resolve(stage, ".demo-code"), "utf8");
const backend = JSON.parse(
  readFileSync(resolve(stage, "backend-deployment.json"), "utf8"),
);
const frontend = JSON.parse(
  readFileSync(resolve(stage, "frontend-deployment.json"), "utf8"),
);
const backendOrigin = new URL(backend.productionUrl).origin;
const origin = new URL(frontend.productionUrl).origin;
assert(new URL(backendOrigin).hostname.startsWith("99learn-timeout-api-"));
assert(new URL(origin).hostname.startsWith("99learn-timeout-web-"));
const destination = new URL(
  "../docs/evidence/issue-6-hosted-timeout.json",
  import.meta.url,
);
const screenshotRoot = new URL(
  "../docs/evidence/screenshots/",
  import.meta.url,
);
mkdirSync(screenshotRoot, { recursive: true });
const record = {
  kind: "controlled_hosted_deadline_verification",
  checked_at: new Date().toISOString(),
  source: JSON.parse(readFileSync(resolve(stage, "manifest.json"), "utf8")),
  frontend: { id: frontend.id, origin },
  backend: { id: backend.id, origin: backendOrigin },
  provider: "In-process 120-second fake; zero OpenRouter network calls",
  checks: [],
};
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({
  viewport: { width: 390, height: 844 },
  reducedMotion: "reduce",
});
const ceilingPage = await browser.newPage();
page.setDefaultTimeout(15_000);
let generationRequests = 0;
page.on("request", (request) => {
  if (request.method() === "POST" && request.url() === `${origin}/api/quizzes`)
    generationRequests++;
});
let ceiling;
try {
  for (const base of [backendOrigin, origin]) {
    const health = await page.request.get(`${base}/api/health`);
    assert.equal(health.status(), 200);
    const denied = await page.request.post(`${base}/api/quizzes`, { data: {} });
    assert.equal(denied.status(), 403);
  }
  record.checks.push(
    "Both actual hosted origins route and reject missing codes",
  );
  await ceilingPage.goto(`${backendOrigin}/api/health`);
  await page.goto(`${origin}/quiz`);
  await page.getByLabel("Demo access code").fill(code);
  await page.getByLabel("Question count").selectOption("10");
  await page.getByLabel("Difficulty", { exact: true }).selectOption("hard");
  const topic = await page
    .getByLabel("Property Topic", { exact: true })
    .inputValue();
  const responsePromise = page.waitForResponse(
    (response) =>
      response.url() === `${origin}/api/quizzes` &&
      response.request().method() === "POST",
    { timeout: 105_000 },
  );
  const ceilingStarted = Date.now();
  ceiling = ceilingPage
    .evaluate(async (probeCode) => {
      const started = Date.now();
      const response = await fetch("/__verification/function-deadline", {
        headers: { "X-Demo-Code": probeCode },
        signal: AbortSignal.timeout(120_000),
      });
      return {
        http_status: response.status,
        elapsed_ms: Date.now() - started,
        error: response.headers.get("x-vercel-error") ?? "",
        body: (await response.text()).slice(0, 1200),
      };
    }, code)
    .catch((error) => ({
      transport_error: error.message.split("\n")[0],
      elapsed_ms: Date.now() - ceilingStarted,
    }));
  const started = Date.now();
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await page
    .getByRole("status")
    .filter({ hasText: "Researching, generating and reviewing" })
    .waitFor();
  assert(
    await page
      .getByRole("button", { name: "Generating your Quiz…" })
      .isDisabled(),
  );
  console.log(
    JSON.stringify({
      progress: "Hosted application and platform deadline requests started",
    }),
  );
  const response = await responsePromise;
  const elapsed = Date.now() - started;
  const data = await response.json();
  record.application = {
    http_status: response.status(),
    elapsed_ms: elapsed,
    response: data,
  };
  assert.equal(response.status(), 504);
  assert.equal(data.outcome, "timeout");
  assert(!("quiz" in data));
  assert.equal(data.metadata.deadline_seconds, 90);
  assert(
    data.metadata.elapsed_ms >= 89_000 && data.metadata.elapsed_ms < 95_000,
  );
  assert(
    elapsed >= 89_000 && elapsed < 95_000,
    "Application response must precede browser/function 95s limit",
  );
  assert.equal(data.metadata.calls.length, 1);
  assert.equal(data.metadata.calls[0].status, "failed");
  const alert = page.getByRole("main").getByRole("alert");
  await alert.waitFor();
  assert((await alert.innerText()).includes("Generation timed out"));
  assert(await alert.evaluate((node) => node === document.activeElement));
  assert.equal(
    await page.getByLabel("Property Topic", { exact: true }).inputValue(),
    topic,
  );
  assert.equal(await page.getByLabel("Question count").inputValue(), "10");
  assert.equal(
    await page.getByLabel("Difficulty", { exact: true }).inputValue(),
    "hard",
  );
  assert.equal(await page.getByLabel("Demo access code").inputValue(), code);
  assert.equal(await page.getByRole("radio").count(), 0);
  assert(
    await page
      .getByRole("button", { name: "Generate a Quiz", exact: true })
      .isEnabled(),
  );
  assert.equal(generationRequests, 1);
  await page.screenshot({
    path: new URL("issue-6-hosted-timeout-mobile.png", screenshotRoot).pathname,
    fullPage: true,
    mask: [page.getByLabel("Demo access code")],
  });
  record.checks.push(
    "Actual 90s application timeout through hosted Next.js rewrite: HTTP 504, no Quiz, focused error, retained Topic/count/Difficulty/code, enabled explicit retry, no automatic retry",
  );
  console.log(
    JSON.stringify({
      progress: "Application timeout received",
      elapsed_ms: elapsed,
    }),
  );

  const savedResponse = page.waitForResponse((response) =>
    response.url().endsWith("/api/examples/valuation-fundamentals"),
  );
  await alert.getByRole("link", { name: "Play the saved example" }).click();
  await page
    .getByRole("button", { name: "Play saved example", exact: true })
    .click();
  const saved = await (await savedResponse).json();
  await page.getByRole("radio").first().waitFor();
  for (let index = 0; index < 5; index++) {
    await page.getByRole("radio").first().check();
    if (index < 4)
      await page
        .getByRole("button", { name: "Next Question", exact: true })
        .click();
  }
  await page.getByRole("button", { name: "Submit Quiz", exact: true }).click();
  await page
    .getByRole("heading", { name: "Your Result", exact: true })
    .waitFor();
  await page.locator("summary").first().press("Enter");
  assert(await page.locator("blockquote").first().isVisible());
  for (const kind of ["Quiz", "Result"]) {
    const download = page.waitForEvent("download");
    await page
      .getByRole("button", { name: `Download ${kind} JSON`, exact: true })
      .click();
    const exported = JSON.parse(
      readFileSync(await (await download).path(), "utf8"),
    );
    assert.deepEqual(exported.quiz, saved.quiz);
    assert.equal(exported.kind, kind.toLowerCase());
    assert(!JSON.stringify(exported).includes(code));
    if (kind === "Result")
      assert.deepEqual(exported.result.score, {
        correct: 1,
        total: 5,
        percentage: 20,
      });
  }
  await page.reload();
  await page
    .getByRole("heading", { name: "Your Result", exact: true })
    .waitFor();
  assert.equal(generationRequests, 1);
  assert(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await page.screenshot({
    path: new URL("issue-6-hosted-timeout-recovery-mobile.png", screenshotRoot)
      .pathname,
    fullPage: true,
  });
  record.checks.push(
    "After timeout: public saved recovery, complete Result, expanded Source, both matching exports, reload, no extra generation and no mobile overflow",
  );
  record.function_ceiling = await ceiling;
  assert.equal(record.function_ceiling.http_status, 504);
  assert(
    (record.function_ceiling.error + record.function_ceiling.body).includes(
      "FUNCTION_INVOCATION_TIMEOUT",
    ),
  );
  assert(
    record.function_ceiling.elapsed_ms >= 93_000 &&
      record.function_ceiling.elapsed_ms < 115_000,
  );
  record.checks.push(
    "Actual platform-enforced function cutoff at configured 95s: HTTP 504 FUNCTION_INVOCATION_TIMEOUT before fixture's 120s sleep completes",
  );
  record.generation_requests = generationRequests;
  record.outcome = "passed";
} catch (error) {
  record.outcome = "failed";
  record.error = error.message;
  if (ceiling) record.function_ceiling ??= await ceiling;
  process.exitCode = 1;
} finally {
  record.generation_requests = generationRequests;
  await browser.close();
  writeFileSync(
    destination,
    JSON.stringify(record, null, 2).replaceAll(code, "[REDACTED]") + "\n",
  );
  console.log(
    JSON.stringify({
      outcome: record.outcome,
      application_ms: record.application?.elapsed_ms,
      function_ms: record.function_ceiling?.elapsed_ms,
      error: record.error,
    }),
  );
}
