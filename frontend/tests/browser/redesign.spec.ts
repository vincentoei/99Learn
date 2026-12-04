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
  await expect(page.getByLabel("Reporting period")).toHaveValue(
    "Q1 2020",
  );
  await page
    .getByLabel("Demo access code", { exact: true })
    .fill("fixture-code");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await expect.poll(() => requests.length).toBe(1);
  expect(requests[0].period).toBe("Q1 2020");
  await page.getByRole("button", { name: /General principles/ }).click();
  await page
    .getByRole("button", { name: "Use this Topic", exact: true })
    .click();
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  await expect.poll(() => requests.length).toBe(2);
  expect(requests[1].period).toBe("");
});
