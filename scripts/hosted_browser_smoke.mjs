// One paid browser request through the deployed Next.js -> FastAPI pipeline.
// Run: node scripts/hosted_browser_smoke.mjs <frontend-origin> [output-json] [request-json]
// Uses the local ignored .env code. Never prints credentials or request headers.
import assert from "node:assert/strict";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { basename, dirname, resolve } from "node:path";

const root = fileURLToPath(new URL("../", import.meta.url));
const require = createRequire(resolve(root, "frontend/package.json"));
const { chromium } = require("playwright");
const settings = Object.fromEntries(
  readFileSync(resolve(root, ".env"), "utf8")
    .split(/\r?\n/)
    .filter((line) => line && !line.startsWith("#"))
    .map((line) => {
      const index = line.indexOf("=");
      return [line.slice(0, index), line.slice(index + 1)];
    }),
);
const code = process.env.SMOKE_DEMO_ACCESS_CODE ?? settings.DEMO_ACCESS_CODE;
assert(code, "Set DEMO_ACCESS_CODE in the ignored root .env first.");
const origin = new URL(process.argv[2]).origin;
const requestSettings = process.argv[4] ? JSON.parse(readFileSync(resolve(process.argv[4]), "utf8")) : {};
const destination = resolve(
  root,
  process.argv[3] ?? "docs/evidence/hosted-browser.json",
);
const screenshotPrefix = process.argv[3]
  ? basename(destination, ".json")
  : "hosted";
mkdirSync(dirname(destination), { recursive: true });
const result = {
  kind: "real_hosted_browser_attempt",
  attempted_at: new Date().toISOString(),
  frontend_origin: origin,
  generation_requests: 0,
  generation_request_count_method:
    "Observed outgoing POST /api/quizzes requests",
  checks: [],
  request: requestSettings,
  network_failures: [],
};
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({
  viewport: { width: 390, height: 844 },
  reducedMotion: "reduce",
});
page.setDefaultTimeout(15_000);
page.on("request", (request) => {
  if (
    request.url() === `${origin}/api/quizzes` &&
    request.method() === "POST"
  ) {
    result.generation_requests++;
  }
});
page.on("requestfailed", request => {
  if (request.url() === `${origin}/api/quizzes` && request.method() === "POST") {
    result.network_failures.push({error: request.failure()?.errorText ?? "unknown", at: new Date().toISOString()});
  }
});
try {
  const navigation = await page.goto(`${origin}/quiz`, { timeout: 30_000 });
  assert.equal(navigation.status(), 200);
  await page.getByLabel("Saved Quiz", { exact: true }).waitFor();
  result.checks.push("public generation screen loads");
  // Inspect actual public JavaScript assets, never request or log secrets remotely.
  const scripts = await page
    .locator("script[src]")
    .evaluateAll((nodes) => nodes.map((node) => node.src));
  let checkedAssets = 0;
  for (const url of [...new Set(scripts)]) {
    if (new URL(url).origin !== origin) continue;
    const response = await page.request.get(url);
    assert(response.ok());
    const text = await response.text();
    for (const name of ["DEMO_ACCESS_CODE", "OPENROUTER_API_KEY"]) {
      if (settings[name])
        assert(
          !text.includes(settings[name]),
          "Secret found in public JavaScript",
        );
    }
    checkedAssets++;
  }
  result.public_client_assets_checked = checkedAssets;
  if (requestSettings.temporal_scope) {
    const label = {timeless: "General principles", current: "Current markets", historical: "Historical learning"}[requestSettings.temporal_scope];
    assert(label, "Unsupported temporal scope");
    await page.getByRole("button", {name: new RegExp(label)}).click();
  }
  if (requestSettings.topic) await page.getByLabel("Property Topic", {exact:true}).fill(requestSettings.topic);
  if (requestSettings.count) await page.getByLabel("Question count").selectOption(String(requestSettings.count));
  if (requestSettings.difficulty) await page.getByLabel("Difficulty", {exact:true}).selectOption(requestSettings.difficulty);
  if (requestSettings.geography) await page.getByLabel("Geography or jurisdiction").fill(requestSettings.geography);
  if (requestSettings.period) await page.getByLabel("Reporting period").fill(requestSettings.period);
  await page.getByLabel("Demo access code").fill(code);
  const started = Date.now();
  result.generation_started_at = new Date(started).toISOString();
  const generated = page.waitForResponse(
    (response) =>
      response.url() === `${origin}/api/quizzes` &&
      response.request().method() === "POST",
    { timeout: 105_000 },
  );
  // Consume both promises together. A short-lived loading message must never
  // discard a real response or leave a pending listener during browser cleanup.
  const [response] = await Promise.all([
    generated,
    page.getByRole("button", { name: "Generate a Quiz", exact: true }).click(),
  ]);
  result.generation_http_status = response.status();
  result.generation_elapsed_ms = Date.now() - started;
  result.response = await response.json();
  if (result.response.outcome !== "success") {
    await page.getByRole("main").getByRole("alert").waitFor();
    result.checks.push(
      "live generation failure withheld candidate and showed actionable error",
    );
    throw new Error(`Hosted generation returned ${result.response.outcome}`);
  }
  const questionCount = result.response.quiz.questions.length;
  assert.equal(questionCount, requestSettings.count ?? 5);
  await page.getByRole("radio").first().waitFor();
  assert(
    await page
      .getByRole("button", { name: "Submit Quiz", exact: true })
      .isDisabled(),
  );
  assert.equal(
    await page.getByText("Correct answer", { exact: true }).count(),
    0,
  );
  result.checks.push(
    `${questionCount} Questions received; incomplete submission blocked; correctness hidden`,
  );
  for (let index = 0; index < questionCount; index++) {
    await page.getByRole("radio").first().check();
    if (index < questionCount - 1)
      await page
        .getByRole("button", { name: "Next Question", exact: true })
        .click();
  }
  assert(
    !(await page
      .getByRole("button", { name: "Submit Quiz", exact: true })
      .isDisabled()),
  );
  assert.equal(
    await page.getByText("Correct answer", { exact: true }).count(),
    0,
  );
  await page.screenshot({
    path: resolve(
      root,
      `docs/evidence/screenshots/${screenshotPrefix}-quiz-mobile.png`,
    ),
    fullPage: true,
  });
  await page.getByRole("button", { name: "Submit Quiz", exact: true }).click();
  await page
    .getByRole("heading", { name: "Your Result", exact: true })
    .waitFor();
  assert.equal(
    await page.getByText("Correct answer", { exact: true }).count(),
    questionCount,
  );
  assert.equal(
    await page.getByText("Your selection", { exact: true }).count(),
    questionCount,
  );
  await page.locator("summary").first().click();
  assert(await page.locator("blockquote").first().isVisible());
  assert(
    await page
      .getByRole("link", { name: /Open Source/ })
      .first()
      .isVisible(),
  );
  result.result_summary = await page.locator(".score").innerText();
  result.checks.push(
    "complete attempt submitted; Result, selections, correct answers and expanded Source evidence visible",
  );
  result.horizontal_overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > innerWidth,
  );
  assert(!result.horizontal_overflow);
  assert(
    !(
      await page.evaluate(() => sessionStorage.getItem("99learn-session-v1"))
    ).includes(code),
  );
  await page.screenshot({
    path: resolve(
      root,
      `docs/evidence/screenshots/${screenshotPrefix}-result-mobile.png`,
    ),
    fullPage: true,
  });
  result.checks.push(
    "mobile layout without horizontal overflow; code absent from sessionStorage",
  );
  assert.equal(
    result.generation_requests,
    1,
    "Expected one generation request",
  );
  result.checks.push("exactly one outgoing generation request observed");
  result.outcome = "passed";
} catch (error) {
  result.outcome = "failed";
  result.error = error.message;
  if (result.generation_started_at && !result.generation_elapsed_ms) result.generation_elapsed_ms = Date.now() - Date.parse(result.generation_started_at);
  if (!page.isClosed()) {
    const alert = page.getByRole("main").getByRole("alert");
    if (await alert.isVisible().catch(() => false)) result.visible_error = await alert.innerText();
  }
  process.exitCode = 1;
} finally {
  await browser.close();
  let serialized = JSON.stringify(result, null, 2);
  for (const name of ["DEMO_ACCESS_CODE", "OPENROUTER_API_KEY"]) {
    if (settings[name])
      serialized = serialized.replaceAll(settings[name], "[REDACTED]");
  }
  serialized = serialized.replaceAll(code, "[REDACTED]");
  writeFileSync(destination, serialized + "\n");
  console.log(
    JSON.stringify({
      outcome: result.outcome,
      generation_requests: result.generation_requests,
      elapsed_ms: result.generation_elapsed_ms,
      client_assets_checked: result.public_client_assets_checked,
      error: result.error,
    }),
  );
}
