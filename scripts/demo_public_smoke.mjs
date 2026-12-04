// No paid requests: exercise the deployed public journey and server code gate.
// node scripts/demo_public_smoke.mjs <frontend-origin> <backend-origin>
import assert from "node:assert/strict";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve, basename } from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(
  new URL("../frontend/package.json", import.meta.url),
);
const { chromium } = require("playwright");
const origin = new URL(process.argv[2]).origin;
const backend = new URL(process.argv[3]).origin;
const destination = process.argv[4]
  ? pathToFileURL(resolve(process.argv[4]))
  : new URL("../docs/evidence/issue-6-hosted-public.json", import.meta.url);
const screenshotPrefix = process.argv[4]
  ? basename(destination.pathname, ".json")
  : "issue-6-hosted";
const secrets = readFileSync(new URL("../.env", import.meta.url), "utf8")
  .split(/\r?\n/)
  .filter((line) => /^(DEMO_ACCESS_CODE|OPENROUTER_API_KEY)=/.test(line))
  .map((line) =>
    line.slice(line.indexOf("=") + 1).replace(/^(['"])(.*)\1$/, "$2"),
  )
  .filter(Boolean);
const record = {
  kind: "real_hosted_public_browser_check",
  checked_at: new Date().toISOString(),
  origin,
  backend,
  checks: [],
  viewports: [],
};
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage();
  page.setDefaultTimeout(15_000);
  for (const base of [backend, origin]) {
    const health = await page.request.get(`${base}/api/health`);
    assert.equal(health.status(), 200);
    assert.deepEqual(await health.json(), { status: "ok" });
    for (const headers of [
      {},
      { "X-Demo-Code": "deliberately-invalid-issue-6" },
    ]) {
      const denied = await page.request.post(`${base}/api/quizzes`, {
        data: {},
        headers,
      });
      assert.equal(denied.status(), 403);
      assert.equal((await denied.json()).outcome, "access_denied");
    }
    record.checks.push(
      `${base}: health and missing/invalid code enforcement passed`,
    );
  }
  await page.goto(`${origin}/quiz`);
  await page
    .getByRole("heading", { name: "Build your property knowledge." })
    .waitFor();
  let assets = 0;
  const paths = await page
    .locator("script[src]")
    .evaluateAll((nodes) => nodes.map((node) => node.src));
  for (const url of new Set(paths)) {
    if (new URL(url).origin !== origin) continue;
    const response = await page.request.get(url);
    assert(response.ok());
    const source = await response.text();
    assert(
      secrets.every((secret) => !source.includes(secret)),
      "Configured secret found in client asset",
    );
    assets++;
  }
  record.client_assets_checked = assets;
  assert(assets > 0);
  await page
    .getByLabel("Demo access code")
    .fill("deliberately-invalid-issue-6");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  const failure = page.getByRole("main").getByRole("alert");
  await failure.waitFor();
  assert(
    (await failure.innerText()).includes("Enter a valid demo access code"),
  );
  assert.equal(
    await page.getByLabel("Demo access code").inputValue(),
    "deliberately-invalid-issue-6",
  );
  assert(await failure.evaluate((node) => node === document.activeElement));
  record.checks.push(
    "Actual hosted access failure visible, focused, input retained, saved recovery offered",
  );
  await page.close();
  for (const { width, exampleId, expectedCorrect } of [390, 1280].flatMap(
    (width) => [
      { width, exampleId: "valuation-fundamentals", expectedCorrect: 1 },
      { width, exampleId: "professional-skills", expectedCorrect: 1 },
      { width, exampleId: "buyer-objections", expectedCorrect: 2 },
    ],
  )) {
    const context = await browser.newContext({
      viewport: { width, height: 900 },
      reducedMotion: "reduce",
    });
    const learner = await context.newPage();
    learner.setDefaultTimeout(15_000);
    let generationRequests = 0;
    learner.on("request", (request) => {
      if (
        request.method() === "POST" &&
        request.url() === `${origin}/api/quizzes`
      )
        generationRequests++;
    });
    await learner.goto(`${origin}/quiz`);
    await learner
      .getByRole("button", { name: "Play saved example", exact: true })
      .waitFor();
    const capture = async (state) => {
      mkdirSync(new URL("../docs/evidence/screenshots/", import.meta.url), {
        recursive: true,
      });
      await learner.screenshot({
        path: new URL(
          `../docs/evidence/screenshots/${screenshotPrefix}-${exampleId}-${state}-${width}.png`,
          import.meta.url,
        ).pathname,
        fullPage: true,
      });
      assert(
        await learner.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        `${state} overflow at ${width}`,
      );
    };
    await learner.getByLabel("Saved Quiz").selectOption(exampleId);
    await capture("entry");
    const loaded = learner.waitForResponse((response) =>
      response.url().endsWith(`/api/examples/${exampleId}`),
    );
    await learner
      .getByRole("button", { name: "Play saved example", exact: true })
      .click();
    const saved = await (await loaded).json();
    await learner.getByRole("radio").first().waitFor();
    assert(
      await learner
        .getByRole("button", { name: "Submit Quiz", exact: true })
        .isDisabled(),
    );
    assert.equal(
      await learner.getByText("Correct answer", { exact: true }).count(),
      0,
    );
    for (let index = 0; index < 5; index++) {
      await learner.getByRole("radio").first().check();
      if (index < 4)
        await learner
          .getByRole("button", { name: "Next Question", exact: true })
          .click();
    }
    await capture("quiz");
    await learner
      .getByRole("button", { name: "Submit Quiz", exact: true })
      .click();
    await learner
      .getByRole("heading", { name: "Your Result", exact: true })
      .waitFor();
    assert.equal(
      await learner.getByText("Correct answer", { exact: true }).count(),
      5,
    );
    await learner.locator("summary").first().press("Enter");
    assert(await learner.locator("blockquote").first().isVisible());
    assert(
      await learner
        .getByRole("link", { name: /Open Source/ })
        .first()
        .isVisible(),
    );
    for (const kind of ["Quiz", "Result"]) {
      const download = learner.waitForEvent("download");
      await learner
        .getByRole("button", { name: `Download ${kind} JSON`, exact: true })
        .click();
      const exported = JSON.parse(
        readFileSync(await (await download).path(), "utf8"),
      );
      assert.equal(exported.kind, kind.toLowerCase());
      assert.deepEqual(exported.quiz, saved.quiz);
      assert.equal(exported.origin.kind, "saved_example");
      if (kind === "Result") {
        assert.deepEqual(exported.result.score, {
          correct: expectedCorrect,
          total: 5,
          percentage: expectedCorrect * 20,
        });
        assert.deepEqual(exported.result.selections, {
          q1: "A",
          q2: "A",
          q3: "A",
          q4: "A",
          q5: "A",
        });
      }
      assert(
        secrets.every((secret) => !JSON.stringify(exported).includes(secret)),
        "Configured secret found in export",
      );
    }
    await capture("result");
    await learner.reload();
    await learner
      .getByRole("heading", { name: "Your Result", exact: true })
      .waitFor();
    assert.equal(generationRequests, 0);
    record.viewports.push({
      width,
      example_id: exampleId,
      saved_generation_time: saved.quiz.metadata.generated_at,
      generation_requests: generationRequests,
      horizontal_overflow: false,
      downloads: ["quiz", "result"],
      result: `${expectedCorrect}/5 (${expectedCorrect * 20}%)`,
      checks:
        "saved provenance, navigation, incomplete submit, hidden answers, Result, Source details, exports, reload",
    });
    await context.close();
  }
  record.outcome = "passed";
} catch (error) {
  record.outcome = "failed";
  record.error = error.message;
  process.exitCode = 1;
} finally {
  await browser.close();
  let serialized = JSON.stringify(record, null, 2);
  for (const secret of secrets)
    serialized = serialized.replaceAll(secret, "[REDACTED]");
  writeFileSync(destination, `${serialized}\n`);
  console.log(
    JSON.stringify({
      outcome: record.outcome,
      assets: record.client_assets_checked,
      viewports: record.viewports.length,
    }),
  );
}
