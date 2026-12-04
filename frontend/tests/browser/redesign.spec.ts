import { test, expect } from "@playwright/test";

for (const [width, height] of [
  [390, 844],
  [1280, 800],
  [320, 568],
]) {
  test(`home fits the viewport and links to rules/setup at ${width}px`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height });
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1 })).toContainText(
      "Small Quizzes.",
    );
    expect(
      await page.evaluate(() => ({
        x: document.documentElement.scrollWidth <= innerWidth,
        y: document.documentElement.scrollHeight <= innerHeight,
      })),
    ).toEqual({ x: true, y: true });
    await page.screenshot({ path: `/tmp/99learn-home-${width}.png` });
    await page.getByRole("link", { name: "Read Rules", exact: true }).click();
    await expect(page.getByRole("heading", { level: 1 })).toContainText(
      "A few rules.",
    );
    await page
      .getByRole("link", { name: "Start Quiz", exact: true })
      .last()
      .click();
    await expect(page.getByLabel("Saved Quiz", { exact: true })).toBeVisible();
    await page.screenshot({
      path: `/tmp/99learn-setup-${width}.png`,
      fullPage: true,
    });
  });
}

test("learning guidance reveals the year only for historical requests and sends no stale year", async ({
  page,
}) => {
  const requests: Record<string, unknown>[] = [];
  await page.route("**/api/quizzes", async (route) => {
    requests.push(route.request().postDataJSON());
    await route.fulfill({
      status: 502,
      contentType: "application/json",
      body: JSON.stringify({
        outcome: "provider_failure",
        message: "Controlled test failure",
      }),
    });
  });
  await page.goto("/quiz");
  await expect(page.getByLabel("Reporting period")).toBeHidden();
  await page.getByRole("button", { name: /Historical learning/ }).click();
  await expect(page.getByLabel("Reporting period")).toBeVisible();
  await page
    .getByRole("button", { name: "Use this Topic", exact: true })
    .click();
  await expect(page.getByLabel("Property Topic", { exact: true })).toHaveValue(
    "Singapore private residential price index in Q1 2020",
  );
  await expect(page.getByLabel("Reporting period")).toHaveValue("Q1 2020");
  await page
    .getByLabel("Demo access code", { exact: true })
    .fill("fixture-code");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await expect.poll(() => requests.length).toBe(1);
  expect(requests[0].period).toBe("Q1 2020");
  expect(requests[0].temporal_scope).toBe("historical");
  await page.getByRole("button", { name: /General principles/ }).click();
  await page
    .getByRole("button", { name: "Use this Topic", exact: true })
    .click();
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await expect.poll(() => requests.length).toBe(2);
  expect(requests[1].period).toBe("");
  expect(requests[1].temporal_scope).toBe("timeless");
});

test("historical period is required with a year before any generation request", async ({
  page,
}) => {
  const requests: string[] = [];
  page.on("request", (request) => {
    if (request.url().endsWith("/api/quizzes")) requests.push(request.url());
  });
  await page.goto("/quiz");
  await page.getByRole("button", { name: /Historical learning/ }).click();
  await page.getByLabel("Demo access code").fill("browser-test-code");
  const period = page.getByLabel("Reporting period");
  await expect(period).toHaveAttribute("required", "");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await expect(period).toBeFocused();
  await period.fill("latest");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  expect(
    await period.evaluate(
      (input: HTMLInputElement) => input.validity.patternMismatch,
    ),
  ).toBe(true);
  expect(requests).toEqual([]);
});

test("Current markets sends explicit mode without requiring a period and explains date failures", async ({
  page,
}) => {
  let submitted: Record<string, unknown> | undefined;
  await page.route("**/api/quizzes", async (route) => {
    submitted = route.request().postDataJSON();
    await route.fulfill({
      status: 422,
      contentType: "application/json",
      body: JSON.stringify({
        outcome: "evidence_shortfall",
        evidence_reason: "publication_date_unknown",
        message:
          "We found Source passages, but could not verify a recent Publication date for them. Your inputs are complete.",
      }),
    });
  });
  await page.goto("/quiz");
  await page.getByRole("button", { name: /Current markets/ }).click();
  await page
    .getByRole("button", { name: "Use this Topic", exact: true })
    .click();
  await page.getByLabel("Question count").selectOption("10");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await expect(page.getByLabel("Reporting period")).toBeHidden();
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  const alert = page.getByRole("main").getByRole("alert");
  await expect(alert).toContainText("Source dates couldn’t be verified");
  await expect(alert).toContainText("Your inputs are complete");
  await expect(alert).toBeFocused();
  expect(submitted).toMatchObject({
    temporal_scope: "current",
    period: "",
    count: 10,
    difficulty: "easy",
    geography: "Singapore",
  });
  await expect(page.getByLabel("Question count")).toHaveValue("10");
  await expect(page.getByLabel("Demo access code")).toHaveValue(
    "browser-test-code",
  );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({
    path: "test-results/current-market-dates-mobile.png",
    fullPage: true,
  });
});
