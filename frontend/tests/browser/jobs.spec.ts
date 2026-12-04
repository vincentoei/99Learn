import { test, expect } from "@playwright/test";
import { readFileSync, writeFileSync } from "node:fs";

const recoveryPath = "/tmp/99learn-durable-recovery-fixture.json";
const auditPath =
  process.env.DURABLE_FIXTURE_AUDIT ?? "/tmp/99learn-durable-audit.jsonl";

test("durable generation survives reload and duplicate starts reuse one run", async ({
  page,
  request,
}) => {
  test.setTimeout(90_000);
  await page.goto("/quiz?generation=durable");
  await expect(
    page.getByText(/Your Quiz can take up to three minutes/),
  ).toBeVisible();
  await page.getByLabel("Demo access code").fill("browser-test-code");
  const admission = page.waitForResponse(
    (response) =>
      response.url().endsWith("/api/generation-jobs") &&
      response.request().method() === "POST",
  );
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  const response = await admission;
  expect(response.status()).toBe(202);
  const job = await response.json();
  const submission = await page.evaluate(() =>
    JSON.parse(sessionStorage.getItem("99learn-generation-job-v1")!),
  );
  expect(JSON.stringify(submission)).not.toContain("browser-test-code");
  const duplicate = await request.post("/api/generation-jobs", {
    data: { idempotency_key: submission.key, request: submission.request },
    headers: { "X-Demo-Code": "browser-test-code" },
  });
  expect(duplicate.status()).toBe(202);
  expect((await duplicate.json()).id).toBe(job.id);
  const denied = await request.get(`/api/generation-jobs/${job.id}`);
  expect(denied.status()).toBe(403);
  const mismatched = await request.post("/api/generation-jobs", {
    data: {
      idempotency_key: submission.key,
      request: { ...submission.request, count: 10 },
    },
    headers: { "X-Demo-Code": "browser-test-code" },
  });
  expect(mismatched.status()).toBe(409);
  await page.reload();
  await expect(page.getByRole("radio")).toHaveCount(4, { timeout: 75_000 });
  const session = await page.evaluate(() =>
    sessionStorage.getItem("99learn-session-v1"),
  );
  expect(session).not.toContain("browser-test-code");
  expect(
    await page.evaluate(() =>
      sessionStorage.getItem("99learn-generation-job-v1"),
    ),
  ).toBeNull();
});

test("durable admission rejects invalid access before starting a job", async ({
  request,
}) => {
  const response = await request.post("/api/generation-jobs", {
    data: { idempotency_key: crypto.randomUUID(), request: {} },
    headers: { "X-Demo-Code": "wrong-code" },
  });
  expect(response.status()).toBe(403);
  expect((await response.json()).outcome).toBe("access_denied");
});

test("lost progress reconnects without a second admission or stored access code", async ({
  page,
  request,
}) => {
  const example = await (
    await request.get("/api/examples/valuation-fundamentals")
  ).json();
  let admissions = 0;
  let checks = 0;
  await page.route("**/api/generation-jobs", async (route) => {
    admissions++;
    await route.fulfill({
      status: 202,
      contentType: "application/json",
      body: JSON.stringify({
        id: "fixture-job",
        token: "fixture-capability",
        created_at: Date.now(),
      }),
    });
  });
  await page.route("**/api/generation-jobs/fixture-job", async (route) => {
    checks++;
    await route.fulfill({
      status: checks === 1 ? 503 : 200,
      contentType: "application/json",
      body: JSON.stringify(
        checks === 1
          ? { message: "Controlled lost connection" }
          : {
              status: "completed",
              result: { outcome: "success", quiz: example.quiz },
            },
      ),
    });
  });
  await page.goto("/quiz?generation=durable");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "Your generation job is saved",
  );
  await page.getByLabel("Demo access code").fill("");
  await page
    .getByRole("button", { name: "Reconnect generation", exact: true })
    .click();
  await expect(page.getByRole("radio")).toHaveCount(4);
  expect(admissions).toBe(1);
});

test("expired generation clears the saved job and permits an explicit new request", async ({
  page,
}) => {
  await page.route("**/api/generation-jobs", (route) =>
    route.fulfill({
      status: 202,
      contentType: "application/json",
      body: JSON.stringify({
        id: "expired-fixture",
        token: "expired-capability",
        created_at: Date.now(),
      }),
    }),
  );
  await page.route("**/api/generation-jobs/expired-fixture", (route) =>
    route.fulfill({
      status: 403,
      contentType: "application/json",
      body: JSON.stringify({ message: "Expired" }),
    }),
  );
  await page.goto("/quiz?generation=durable");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "unavailable or expired",
  );
  await expect(
    page.getByRole("button", { name: "Generate a Quiz", exact: true }),
  ).toBeEnabled();
  expect(
    await page.evaluate(() =>
      sessionStorage.getItem("99learn-generation-job-v1"),
    ),
  ).toBeNull();
});

test("slow provider completes beyond ninety seconds after browser reload", async ({
  page,
}) => {
  test.skip(process.env.RUN_SLOW_DURABLE_TEST !== "1");
  test.setTimeout(170_000);
  let admissions = 0;
  page.on("request", (request) => {
    if (
      request.url().endsWith("/api/generation-jobs") &&
      request.method() === "POST"
    )
      admissions++;
  });
  await page.goto("/quiz?generation=durable");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await expect
    .poll(
      () =>
        page.evaluate(() =>
          Boolean(
            JSON.parse(
              sessionStorage.getItem("99learn-generation-job-v1") ?? "null",
            )?.job,
          ),
        ),
      { timeout: 30_000 },
    )
    .toBe(true);
  const saved = await page.evaluate(() =>
    JSON.parse(sessionStorage.getItem("99learn-generation-job-v1")!),
  );
  writeFileSync(recoveryPath, JSON.stringify(saved));
  await page.reload();
  await expect(page.getByLabel("Demo access code")).toHaveValue("");
  await expect(page.getByRole("radio")).toHaveCount(4, { timeout: 140_000 });
  const session = await page.evaluate(() =>
    JSON.parse(sessionStorage.getItem("99learn-session-v1")!),
  );
  expect(session.quiz.metadata.elapsed_ms).toBeGreaterThan(90_000);
  expect(session.quiz.metadata.calls).toHaveLength(3);
  expect(admissions).toBe(1);
  expect(readFileSync(auditPath, "utf8").trim().split("\n")).toHaveLength(3);
  await page.screenshot({
    path: "/tmp/99learn-durable-slow-completed.png",
    fullPage: true,
  });
});

test("completed job survives server restart without reissuing provider calls", async ({
  request,
}) => {
  test.skip(process.env.RUN_DURABLE_RESTART_TEST !== "1");
  const saved = JSON.parse(readFileSync(recoveryPath, "utf8"));
  const before = readFileSync(auditPath, "utf8");
  const response = await request.get(`/api/generation-jobs/${saved.job.id}`, {
    headers: { Authorization: `Bearer ${saved.job.token}` },
  });
  expect(response.status()).toBe(200);
  expect((await response.json()).result.outcome).toBe("success");
  const duplicate = await request.post("/api/generation-jobs", {
    data: { idempotency_key: saved.key, request: saved.request },
    headers: { "X-Demo-Code": "browser-test-code" },
  });
  expect(duplicate.status()).toBe(202);
  expect((await duplicate.json()).id).toBe(saved.job.id);
  expect(readFileSync(auditPath, "utf8")).toBe(before);
});

test("an uncertain paid step stops without automatic retries", async ({
  page,
}) => {
  test.skip(process.env.RUN_DURABLE_UNCERTAIN_TEST !== "1");
  test.setTimeout(60_000);
  await page.goto("/quiz?generation=durable");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "No automatic paid retry was made",
    { timeout: 40_000 },
  );
  expect(readFileSync(auditPath, "utf8").trim().split("\n")).toHaveLength(1);
});
