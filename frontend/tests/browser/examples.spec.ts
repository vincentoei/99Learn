import { test, expect, type Download } from "@playwright/test";
import { readFile } from "node:fs/promises";

async function jsonDownload(download: Download) {
  expect(download.suggestedFilename()).toMatch(/\.json$/);
  const path = await download.path();
  return JSON.parse(await readFile(path!, "utf8"));
}

for (const creditsExhausted of [false, true]) {
  test(`real saved example preserves the journey and exports ${creditsExhausted ? "after credits exhaustion" : "without credentials"}`, async ({
    page,
  }) => {
    await page.setViewportSize(
      creditsExhausted
        ? { width: 1280, height: 900 }
        : { width: 390, height: 844 },
    );
    const original = JSON.parse(
      await readFile("../backend/examples/valuation-fundamentals.json", "utf8"),
    ).quiz;
    let generationRequests = 0;
    page.on("request", (request) => {
      if (request.url().endsWith("/api/quizzes")) generationRequests++;
    });
    await page.goto("/quiz");
    if (creditsExhausted) {
      await page.route("**/api/quizzes", (route) =>
        route.fulfill({
          status: 502,
          contentType: "application/json",
          body: JSON.stringify({
            outcome: "credits_exhausted",
            message: "Generation credits exhausted.",
          }),
        }),
      );
      await page.getByLabel("Demo access code").fill("browser-test-code");
      await page.getByRole("button", { name: "Generate a Quiz" }).click();
      await expect(page.getByRole("main").getByRole("alert")).toContainText(
        "Generation budget unavailable",
      );
    }
    await page.screenshot({
      path: `test-results/saved-entry-${creditsExhausted ? "desktop" : "mobile"}.png`,
      fullPage: true,
    });
    await page.getByRole("button", { name: "Play saved example" }).click();
    await expect(
      page.getByText("Question 1 of 5", { exact: true }),
    ).toBeVisible();
    await expect(
      page.getByLabel("Saved example context").locator("time"),
    ).toHaveAttribute("datetime", original.metadata.generated_at);
    await expect(page.getByLabel("Saved example context")).toContainText(
      "not refreshed",
    );
    await expect(page.getByLabel("Topic context")).toContainText(
      "Timeless skills",
    );
    await expect(
      page.getByRole("button", { name: "Submit Quiz" }),
    ).toBeDisabled();
    await expect(page.getByText("Correct answer", { exact: true })).toHaveCount(
      0,
    );
    await expect(page.locator("blockquote")).toHaveCount(0);
    const quizDownload = page.waitForEvent("download");
    await page.getByRole("button", { name: "Download Quiz JSON" }).click();
    const quizExport = await jsonDownload(await quizDownload);
    expect(quizExport.schema_version).toBe(1);
    expect(quizExport.kind).toBe("quiz");
    expect(quizExport.origin.kind).toBe("saved_example");
    expect(quizExport.quiz).toEqual(original);
    expect(quizExport).not.toHaveProperty("result");

    const firstChoice = original.questions[0].correct_choice_id;
    const secondWrongChoice =
      original.questions[1].correct_choice_id === "A" ? "B" : "A";
    const choiceIndex = (id: string) => ["A", "B", "C", "D"].indexOf(id);
    await page.getByRole("radio").nth(choiceIndex(firstChoice)).check();
    await page.getByRole("button", { name: "Next Question" }).click();
    await page.getByRole("radio").nth(choiceIndex(secondWrongChoice)).check();
    await page.getByRole("button", { name: "Previous", exact: true }).click();
    await expect(
      page.getByRole("radio").nth(choiceIndex(firstChoice)),
    ).toBeChecked();
    await page.reload();
    await expect(
      page.getByRole("radio").nth(choiceIndex(firstChoice)),
    ).toBeChecked();
    await page
      .getByRole("button", { name: "Question 2, answered", exact: true })
      .click();
    await expect(
      page.getByRole("radio").nth(choiceIndex(secondWrongChoice)),
    ).toBeChecked();
    const selections: Record<string, string> = {
      q1: firstChoice,
      q2: secondWrongChoice,
    };
    for (let index = 2; index < 5; index++) {
      await page
        .getByRole("button", {
          name: `Question ${index + 1}, unanswered`,
          exact: true,
        })
        .click();
      const choice = original.questions[index].correct_choice_id;
      selections[`q${index + 1}`] = choice;
      await page
        .getByRole("radio")
        .nth(["A", "B", "C", "D"].indexOf(choice))
        .check();
    }
    await page.getByRole("button", { name: "Submit Quiz" }).click();
    await expect(
      page.getByRole("heading", { name: "Your Result", exact: true }),
    ).toBeFocused();
    await expect(page.getByText("4 / 5", { exact: true })).toBeVisible();
    await expect(page.getByText("Correct answer", { exact: true })).toHaveCount(
      5,
    );
    await page.locator("details").first().locator("summary").click();
    await expect(page.locator("blockquote").first()).toHaveText(
      original.questions[0].citations[0].quote,
    );
    const firstSource = original.sources.find(
      (source: { id: string }) =>
        source.id === original.questions[0].citations[0].source_id,
    );
    await expect(
      page
        .getByRole("link", {
          name: `Open Source: ${firstSource.title} (opens in a new tab)`,
        })
        .first(),
    ).toHaveAttribute("href", firstSource.url);
    await expect(page.locator(".explanation").first()).toHaveText(
      original.questions[0].explanation,
    );
    const resultDownload = page.waitForEvent("download");
    await page.getByRole("button", { name: "Download Result JSON" }).click();
    const resultExport = await jsonDownload(await resultDownload);
    expect(resultExport.kind).toBe("result");
    expect(resultExport.quiz).toEqual(original);
    expect(resultExport.origin).toEqual(quizExport.origin);
    expect(resultExport.result.selections).toEqual(selections);
    expect(resultExport.result.score).toEqual({
      correct: 4,
      total: 5,
      percentage: 80,
    });
    expect(Number.isNaN(Date.parse(resultExport.result.submitted_at))).toBe(
      false,
    );
    expect(JSON.stringify(resultExport)).not.toMatch(
      /browser-test-code|fixture-key|X-Demo-Code|OPENROUTER_API_KEY/,
    );
    await page.screenshot({
      path: `test-results/saved-result-${creditsExhausted ? "desktop" : "mobile"}.png`,
      fullPage: true,
    });
    await page.reload();
    await expect(page.getByText("4 / 5", { exact: true })).toBeVisible();
    await expect(page.getByLabel("Saved example context")).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    const restoredDownload = page.waitForEvent("download");
    await page.getByRole("button", { name: "Download Result JSON" }).click();
    expect(await jsonDownload(await restoredDownload)).toEqual(resultExport);
    await page.getByRole("button", { name: "Start another Quiz" }).click();
    await expect(page.getByLabel("Demo access code")).toHaveValue("");
    expect(generationRequests).toBe(creditsExhausted ? 1 : 0);
  });
}

for (const unavailable of ["validation", "connection"]) {
  test(`saved example ${unavailable} failure is visible and leaves generation settings usable`, async ({
    page,
  }) => {
    await page.route("**/api/examples/valuation-fundamentals", (route) =>
      unavailable === "validation"
        ? route.fulfill({
            status: 503,
            contentType: "application/json",
            body: JSON.stringify({
              outcome: "example_unavailable",
              message: "This saved example failed validation.",
            }),
          })
        : route.abort(),
    );
    await page.goto("/quiz");
    await page
      .getByLabel("Property Topic", { exact: true })
      .fill("Singapore housing prices");
    await page.getByRole("button", { name: "Play saved example" }).click();
    await expect(page.getByRole("main").getByRole("alert")).toContainText(
      "could not be loaded or failed validation",
    );
    await expect(page.getByRole("radio")).toHaveCount(0);
    await expect(
      page.getByLabel("Property Topic", { exact: true }),
    ).toHaveValue("Singapore housing prices");
    await expect(
      page.getByRole("button", { name: "Play saved example" }),
    ).toBeEnabled();
    await expect(
      page.getByRole("button", { name: "Download Quiz JSON" }),
    ).toHaveCount(0);
  });
}

for (const id of ["professional-skills", "buyer-objections"]) {
  test(`evaluation example ${id} plays publicly with original evidence and exports`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    const original = JSON.parse(
      await readFile(`../backend/examples/${id}.json`, "utf8"),
    );
    let paidRequests = 0;
    page.on("request", (request) => {
      if (request.url().endsWith("/api/quizzes")) paidRequests++;
    });
    await page.goto("/quiz");
    await page.getByLabel("Saved Quiz").selectOption(id);
    await page.screenshot({
      path: `test-results/${id}-entry.png`,
      fullPage: true,
    });
    await page
      .getByRole("button", { name: "Play saved example", exact: true })
      .click();
    await expect(page.getByLabel("Saved example context")).toContainText(
      "not refreshed",
    );
    await expect(page.getByText("Correct answer", { exact: true })).toHaveCount(
      0,
    );
    for (let index = 0; index < 5; index++) {
      const question = original.quiz.questions[index];
      await expect(
        page.getByRole("heading", { name: question.text, exact: true }),
      ).toBeVisible();
      await page.getByRole("radio").nth(0).check();
      if (index < 4)
        await page.getByRole("button", { name: "Next Question" }).click();
    }
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.getByRole("button", { name: "Submit Quiz" }).click();
    await expect(
      page.getByRole("heading", { name: "Your Result", exact: true }),
    ).toBeVisible();
    await page.locator("details").first().locator("summary").click();
    await expect(page.locator("blockquote").first()).toHaveText(
      original.quiz.questions[0].citations[0].quote,
    );
    const downloaded = page.waitForEvent("download");
    await page.getByRole("button", { name: "Download Result JSON" }).click();
    const result = await jsonDownload(await downloaded);
    expect(result.quiz).toEqual(original.quiz);
    expect(result.origin.id).toBe(id);
    expect(paidRequests).toBe(0);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.screenshot({
      path: `test-results/${id}-result.png`,
      fullPage: true,
    });
  });
}
