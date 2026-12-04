import { test, expect } from "@playwright/test";
import { readFile } from "node:fs/promises";

for (const [outcome, title, action] of [
  [
    "credits_exhausted",
    "Generation budget unavailable",
    "Ask the demo owner to check credits.",
  ],
  ["refused", "Request refused", "Refine the Topic before trying again."],
  [
    "incomplete_output",
    "Incomplete provider response",
    "Try generation again when ready.",
  ],
  ["timeout", "Generation timed out", "Try generation again when ready."],
  [
    "call_limit",
    "Generation call allowance reached",
    "Refine the Topic before trying again.",
  ],
] as const) {
  test(`${outcome} shows a distinct failure and preserves input without automatic retries`, async ({
    page,
  }) => {
    let calls = 0;
    await page.route("**/api/quizzes", async (route) => {
      calls++;
      await route.fulfill({
        status: 502,
        contentType: "application/json",
        body: JSON.stringify({ outcome, message: action }),
      });
    });
    await page.goto("/quiz");
    await page.getByLabel("Demo access code").fill("browser-test-code");
    await page.getByRole("button", { name: "Generate a Quiz" }).click();
    await expect(page.getByRole("main").getByRole("alert")).toContainText(
      title,
    );
    await expect(page.getByRole("main").getByRole("alert")).toContainText(
      action,
    );
    await expect(page.getByLabel("Demo access code")).toHaveValue(
      "browser-test-code",
    );
    expect(calls).toBe(1);
  });
}

test("evidence shortfall preserves settings and requires explicit Topic refinement recovery", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/quiz");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page.getByRole("button", { name: "Refine Topic", exact: true }).click();
  await page
    .getByLabel("Topic refinement")
    .fill("A narrow Topic with no evidence");
  await page.getByRole("button", { name: "Generate a Quiz" }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "No usable Source passages",
  );
  await expect(page.getByLabel("Topic refinement")).toHaveValue(
    "A narrow Topic with no evidence",
  );
  await expect(page.getByLabel("Demo access code")).toHaveValue(
    "browser-test-code",
  );
  await expect(page.getByLabel("Quiz settings")).toContainText("5 Questions");
  await expect(page.getByLabel("Quiz settings")).toContainText("Easy");
  await expect(
    page.getByRole("heading", {
      name: "Choose your property Topic",
      exact: true,
    }),
  ).toBeVisible();
  await expect(page.getByRole("radio")).toHaveCount(0);
  await page.screenshot({
    path: "test-results/shortfall-mobile.png",
    fullPage: true,
  });
  // Editing is free. A second request is made only after the Learner submits.
  let recoveryRequests = 0;
  page.on("request", (request) => {
    if (request.url().endsWith("/api/quizzes")) recoveryRequests++;
  });
  await page.getByRole("button", { name: "Refine Topic", exact: true }).click();
  await expect(page.getByLabel("Topic refinement")).toBeFocused();
  await page
    .getByLabel("Topic refinement")
    .fill("Comparable sales, location and condition");
  expect(recoveryRequests).toBe(0);
  await page.getByRole("button", { name: "Generate a Quiz" }).click();
  await expect(
    page.getByText("Question 1 of 5", { exact: true }),
  ).toBeVisible();
  expect(recoveryRequests).toBe(1);
});

test("Learner can request the default Quiz", async ({ page }) => {
  await page.goto("/quiz");
  await expect(
    page.getByRole("heading", { name: "Follow your curiosity." }),
  ).toBeVisible();
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page.getByRole("button", { name: "Generate a Quiz" }).click();
  await expect(
    page.getByRole("heading", { name: /what is true about comparable sales/i }),
  ).toBeVisible();
});

test("complete generated Quiz preserves answers, hides correctness and reveals evidence in Results", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/quiz");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  const generated = page.waitForResponse((response) =>
    response.url().endsWith("/api/quizzes"),
  );
  await page.getByRole("button", { name: "Generate a Quiz" }).click();
  const originalQuiz = (await (await generated).json()).quiz;
  await expect(
    page.getByText("Question 1 of 5", { exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Submit Quiz" }),
  ).toBeDisabled();
  await expect(page.getByText("Correct answer", { exact: true })).toHaveCount(
    0,
  );
  await expect(page.getByText("Evidence from", { exact: false })).toHaveCount(
    0,
  );
  await page.getByRole("radio").first().focus();
  await page.keyboard.press("Space");
  await page.getByRole("button", { name: "Next Question" }).click();
  await page.getByRole("button", { name: "Previous", exact: true }).click();
  await expect(page.getByRole("radio").first()).toBeChecked();
  expect(
    await page.evaluate(() => sessionStorage.getItem("99learn-session-v1")),
  ).not.toContain("browser-test-code");
  await page.reload();
  await expect(page.getByRole("radio").first()).toBeChecked();
  // Fixture answer key is A on every Question. Choose B on q2 and q4: 3/5.
  for (let index = 1; index < 5; index++) {
    await page.getByRole("button", { name: "Next Question" }).click();
    await page
      .getByRole("radio")
      .nth(index === 1 || index === 3 ? 1 : 0)
      .check();
  }
  await expect(
    page.getByText("5 of 5 answered", { exact: true }),
  ).toBeVisible();
  await expect(page.getByRole("button", { name: "Submit Quiz" })).toBeEnabled();
  await expect(page.getByText("Correct answer", { exact: true })).toHaveCount(
    0,
  );
  await page.screenshot({
    path: "test-results/quiz-mobile.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Submit Quiz" }).click();
  await expect(
    page.getByRole("heading", { name: "Your Result", exact: true }),
  ).toBeFocused();
  await expect(page.getByText("3 / 5", { exact: true })).toBeVisible();
  await expect(page.getByText("(60%)", { exact: true })).toBeVisible();
  await expect(page.getByText("Correct answer", { exact: true })).toHaveCount(
    5,
  );
  await expect(page.getByText("Your selection", { exact: true })).toHaveCount(
    5,
  );
  await expect(page.getByText("Incorrect", { exact: true })).toHaveCount(2);
  await expect(page.getByLabel("Saved example context")).toHaveCount(0);
  const resultDownload = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download Result JSON" }).click();
  const downloaded = await resultDownload;
  const exported = JSON.parse(
    await readFile((await downloaded.path())!, "utf8"),
  );
  expect(exported.kind).toBe("result");
  expect(exported.origin).toEqual({ kind: "generated" });
  expect(exported.quiz).toEqual(originalQuiz);
  expect(exported.result.selections).toEqual({
    q1: "A",
    q2: "B",
    q3: "A",
    q4: "B",
    q5: "A",
  });
  expect(exported.result.score).toEqual({
    correct: 3,
    total: 5,
    percentage: 60,
  });
  expect(JSON.stringify(exported)).not.toMatch(
    /browser-test-code|fixture-key|X-Demo-Code/,
  );
  await page
    .getByText("Evidence from Comparable sales", { exact: true })
    .click();
  await expect(
    page.getByRole("link", { name: /Open Source: Comparable sales/ }),
  ).toHaveAttribute("href", "https://example.org/valuation/0");
  await expect(
    page.getByText("Publication date: unknown", { exact: false }).first(),
  ).toBeVisible();
  await expect(page.getByText(/Retrieved:/).first()).toBeVisible();
  await expect(page.locator("blockquote").first()).toContainText(
    "Comparable sales use recently sold similar properties",
  );
  await expect(
    page.getByText(/full Source was not inspected/).first(),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
  await page.screenshot({
    path: "test-results/results-mobile.png",
    fullPage: true,
  });
  await page.reload();
  await expect(page.getByText("3 / 5", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Start another Quiz" }).click();
  await expect(page.getByLabel("Demo access code")).toHaveValue("");
});

test("invalid access code shows actionable failure and keeps the request", async ({
  page,
}) => {
  await page.goto("/quiz");
  await page.getByLabel("Demo access code").fill("wrong-code");
  await page.getByRole("button", { name: "Generate a Quiz" }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "Enter a valid demo access code",
  );
  await expect(page.getByLabel("Demo access code")).toHaveValue("wrong-code");
  await expect(
    page.getByRole("button", { name: "Generate a Quiz" }),
  ).toBeEnabled();
  await page.screenshot({
    path: "test-results/access-failure-desktop.png",
    fullPage: true,
  });
});

test("loading truthfully reports elapsed wait and a provider failure can be retried", async ({
  page,
}) => {
  await page.route("**/api/quizzes", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 1200));
    await route.fulfill({
      status: 502,
      contentType: "application/json",
      body: JSON.stringify({
        outcome: "provider_failure",
        message: "Provider unavailable. Please retry generation.",
      }),
    });
  });
  await page.goto("/quiz");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page.getByRole("button", { name: "Generate a Quiz" }).click();
  await expect(page.getByRole("status")).toContainText(
    "Researching, generating and reviewing",
  );
  await expect(
    page.getByRole("button", { name: "Generating your Quiz…" }),
  ).toBeDisabled();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "Please retry generation",
  );
  await expect(page.getByLabel("Demo access code")).toHaveValue(
    "browser-test-code",
  );
});

test("scoped controls survive clarification and an explicit five-Question offer through Result", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/quiz");
  await expect(page.getByLabel("Question count")).toHaveValue("5");
  await page
    .getByLabel("Property Topic", { exact: true })
    .fill("Local property valuation principles");
  await page.getByLabel("Question count").selectOption("10");
  await page.getByLabel("Difficulty", { exact: true }).selectOption("hard");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page.getByRole("button", { name: "Generate a Quiz" }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "Which geography",
  );
  await expect(page.getByLabel("Property Topic", { exact: true })).toHaveValue(
    "Local property valuation principles",
  );
  await expect(page.getByLabel("Question count")).toHaveValue("10");
  await expect(page.getByLabel("Difficulty", { exact: true })).toHaveValue(
    "hard",
  );
  await expect(page.getByLabel("Geography or jurisdiction")).toBeFocused();
  await page.getByLabel("Geography or jurisdiction").fill("Singapore");
  await page.getByRole("button", { name: "Generate a Quiz" }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "Only five Questions passed",
  );
  await expect(page.getByRole("radio")).toHaveCount(0);
  await page.screenshot({
    path: "test-results/scoped-offer-mobile.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Accept five Questions" }).click();
  await expect(
    page.getByText("Question 1 of 5", { exact: true }),
  ).toBeVisible();
  await expect(page.getByLabel("Topic context")).toContainText("Singapore");
  await expect(page.getByLabel("Topic context")).toContainText("Hard");
  await expect(page.getByLabel("Topic context")).toContainText("requested 10");
  for (let i = 0; i < 5; i++) {
    await page.getByRole("radio").first().check();
    if (i < 4)
      await page.getByRole("button", { name: "Next Question" }).click();
  }
  await page.getByRole("button", { name: "Submit Quiz" }).click();
  await expect(page.getByText("5 / 5", { exact: true })).toBeVisible();
  await expect(page.getByLabel("Topic context")).toContainText("Singapore");
  await page.reload();
  await expect(page.getByLabel("Topic context")).toContainText("Hard");
  await page.screenshot({
    path: "test-results/scoped-result-mobile.png",
    fullPage: true,
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});

test("a historical Topic in General principles focuses the learning mode correction", async ({
  page,
}) => {
  await page.goto("/quiz");
  await page
    .getByLabel("Property Topic", { exact: true })
    .fill("Historical property valuation");
  await page.getByLabel("Geography or jurisdiction").fill("Singapore");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page.getByRole("button", { name: "Generate a Quiz" }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "Your Topic and learning mode describe different time contexts",
  );
  await expect(
    page.getByRole("button", { name: /General principles/ }),
  ).toBeFocused();
  await expect(page.getByLabel("Geography or jurisdiction")).toHaveValue(
    "Singapore",
  );
});
