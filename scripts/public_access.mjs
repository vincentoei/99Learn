// Anonymous Chromium context: no login, saved auth state or provider credentials.
import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(
  new URL("../frontend/package.json", import.meta.url),
);
const { chromium } = require("playwright");
const branch = process.argv[2] || "main";
const browser = await chromium.launch();
const record = {
  checked_at: new Date().toISOString(),
  kind: "anonymous_public_access",
  branch,
  authentication:
    "Fresh Chromium context, no storageState, Authorization headers or signed-in account",
  checks: [],
};
try {
  const context = await browser.newContext();
  const page = await context.newPage();
  const repo = await page.goto("https://github.com/vincentoei/99Learn");
  assert.equal(repo.status(), 200);
  assert(
    (await page.getByRole("link", { name: "Sign in", exact: true }).count()) >
      0,
  );
  record.checks.push({
    url: repo.url(),
    http_status: repo.status(),
    signed_out_sign_in_link: true,
  });
  for (const path of [
    "README.md",
    "backend/examples/valuation-fundamentals.json",
    ...(branch === "main"
      ? []
      : [
          "backend/examples/professional-skills.json",
          "backend/examples/buyer-objections.json",
          "docs/evaluation/prompts.md",
          "docs/evaluation/assessment.md",
          "docs/evaluation/remediation/editorial-review.json",
          "docs/evaluation/remediation/editorial-revisions.json",
        ]),
  ]) {
    const url = `https://raw.githubusercontent.com/vincentoei/99Learn/${branch}/${path}`;
    const response = await context.request.get(url);
    assert.equal(response.status(), 200, path);
    const matchesReviewedRecord = path.startsWith("backend/examples/");
    if (matchesReviewedRecord) {
      assert.deepEqual(
        await response.json(),
        JSON.parse(
          readFileSync(new URL(`../${path}`, import.meta.url), "utf8"),
        ),
        path,
      );
    }
    record.checks.push({
      url,
      http_status: response.status(),
      authenticated: false,
      ...(matchesReviewedRecord ? { matches_local_reviewed_record: true } : {}),
    });
  }
  for (const path of [
    "",
    "/api/health",
    "/api/examples/valuation-fundamentals",
    "/api/examples/professional-skills",
    "/api/examples/buyer-objections",
  ]) {
    const response = await context.request.get(
      `https://99learn-web.vercel.app${path}`,
    );
    record.checks.push({
      url: response.url(),
      http_status: response.status(),
      authenticated: false,
    });
    if (
      !path.includes("professional-skills") &&
      !path.includes("buyer-objections")
    )
      assert.equal(response.status(), 200);
  }
  record.outcome = "passed";
} catch (error) {
  record.outcome = "failed";
  record.error = error.message;
  process.exitCode = 1;
} finally {
  await browser.close();
  writeFileSync(
    new URL("../docs/evaluation/public-access.json", import.meta.url),
    JSON.stringify(record, null, 2) + "\n",
  );
  console.log(
    JSON.stringify({ outcome: record.outcome, checks: record.checks.length }),
  );
}
