import { test, expect, type Page, type Locator } from "@playwright/test";
import { readFile } from "node:fs/promises";

async function tabTo(page: Page, target: Locator) {
  for (let index = 0; index < 45; index++) {
    await page.keyboard.press("Tab");
    if (await target.evaluate((node) => node === document.activeElement))
      return;
  }
  await expect(target).toBeFocused();
}

test("Topic examples explain live generation without submitting or replacing input", async ({
  page,
}) => {
  let calls = 0;
  page.on("request", (request) => {
    if (request.url().endsWith("/api/quizzes")) calls++;
  });
  await page.goto("/quiz");
  await expect(
    page.getByRole("heading", { name: "Choose your property Topic" }),
  ).toBeVisible();
  await expect(
    page.getByLabel("Property Topic", { exact: true }),
  ).toHaveAccessibleDescription(/Singapore.*buyer objections.*valuation/i);
  await expect(
    page.getByText(/Live generation uses the demo owner/),
  ).toBeVisible();
  expect(calls).toBe(0);
});

for (const width of [320, 768, 1280]) {
  test(`keyboard completes saved Quiz and exports at ${width}px`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.emulateMedia({
      reducedMotion: width === 320 ? "reduce" : "no-preference",
    });
    await page.goto("/quiz");
    await page.keyboard.press("Tab");
    await expect(
      page.getByRole("link", { name: "Skip to main content" }),
    ).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.getByRole("main")).toBeFocused();
    await tabTo(page, page.getByRole("button", { name: "Play saved example" }));
    await page.keyboard.press("Enter");
    await expect(page.getByRole("heading", { level: 1 })).toBeFocused();
    await expect(
      page.getByRole("button", { name: "Submit Quiz", exact: true }),
    ).toBeDisabled();
    await expect(page.getByRole("status")).toContainText("5 remaining");
    for (let index = 0; index < 5; index++) {
      await tabTo(page, page.getByRole("radio").first());
      await page.keyboard.press("Space");
      if (index < 4) {
        await tabTo(
          page,
          page.getByRole("button", { name: "Next Question", exact: true }),
        );
        await page.keyboard.press("Enter");
        await expect(page.getByRole("heading", { level: 1 })).toBeFocused();
      }
    }
    await tabTo(
      page,
      page.getByRole("button", { name: "Question 1, answered", exact: true }),
    );
    await page.keyboard.press("Enter");
    await expect(page.getByRole("radio").first()).toBeChecked();
    await expect(page.getByRole("progressbar")).toHaveAttribute("value", "5");
    await tabTo(
      page,
      page.getByRole("button", { name: "Submit Quiz", exact: true }),
    );
    await page.keyboard.press("Enter");
    await expect(
      page.getByRole("heading", { name: "Your Result", exact: true }),
    ).toBeFocused();
    await expect(page.getByText("Correct answer", { exact: true })).toHaveCount(
      5,
    );
    await tabTo(page, page.locator("summary").first());
    await page.keyboard.press("Enter");
    await expect(page.locator("blockquote").first()).toBeVisible();
    await page.keyboard.press("Tab");
    await expect(
      page.getByRole("link", { name: /Open Source/ }).first(),
    ).toBeFocused();
    if (width === 320) {
      expect(
        await page
          .getByRole("heading", { name: "Your Result", exact: true })
          .evaluate((node) => getComputedStyle(node.parentElement!).transform),
      ).toBe("none");
      expect(
        await page
          .getByRole("button", { name: "Download Quiz JSON" })
          .evaluate((node) => getComputedStyle(node).transitionDuration),
      ).toBe("0s");
    }
    for (const kind of ["Quiz", "Result"]) {
      await tabTo(
        page,
        page.getByRole("button", {
          name: `Download ${kind} JSON`,
          exact: true,
        }),
      );
      const downloaded = page.waitForEvent("download");
      await page.keyboard.press("Enter");
      const exported = JSON.parse(
        await readFile((await (await downloaded).path())!, "utf8"),
      );
      expect(exported.kind).toBe(kind.toLowerCase());
      expect(exported.quiz.questions).toHaveLength(5);
      expect(JSON.stringify(exported)).not.toMatch(
        /browser-test-code|fixture-key/,
      );
    }
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.screenshot({
      path: `test-results/issue-6-result-${width}.png`,
      fullPage: true,
    });
    await tabTo(page, page.getByRole("button", { name: "Start another Quiz" }));
    await page.keyboard.press("Enter");
    await expect(
      page.getByRole("heading", { name: "Follow your curiosity." }),
    ).toBeFocused();
    await page.screenshot({
      path: `test-results/issue-6-entry-${width}.png`,
      fullPage: true,
    });
  });
}

test("access errors receive focus and identify the field without losing settings", async ({
  page,
}) => {
  await page.goto("/quiz");
  await page.getByLabel("Demo access code").fill("wrong-code");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .press("Enter");
  const error = page.getByRole("main").getByRole("alert");
  await expect(error).toBeFocused();
  await expect(page.getByLabel("Demo access code")).toHaveAttribute(
    "aria-invalid",
    "true",
  );
  await expect(page.getByLabel("Demo access code")).toHaveAccessibleDescription(
    /Enter a valid demo access code/,
  );
  await expect(page.getByLabel("Demo access code")).toHaveValue("wrong-code");
  await expect(page.getByLabel("Property Topic", { exact: true })).toHaveValue(
    /Property valuation/,
  );
});

test("loading announces a stable message outside busy content and provider failure offers saved recovery", async ({
  page,
}) => {
  let release!: () => void;
  const held = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/api/quizzes", async (route) => {
    await held;
    await route.fulfill({
      status: 502,
      contentType: "application/json",
      body: JSON.stringify({
        outcome: "provider_failure",
        message: "Provider unavailable. Try again when ready.",
      }),
    });
  });
  await page.goto("/quiz");
  await page.getByLabel("Demo access code").fill("browser-test-code");
  await page
    .getByRole("button", { name: "Generate a Quiz", exact: true })
    .click();
  const status = page
    .getByRole("status")
    .filter({ hasText: "Researching, generating and reviewing" });
  await expect(status).toHaveText(
    "Researching, generating and reviewing your Quiz…",
  );
  expect(
    await status.evaluate(
      (node) => node.closest('[aria-busy="true"]') !== null,
    ),
  ).toBe(false);
  await expect(page.getByText(/\d+s elapsed/)).toBeVisible();
  release();
  await expect(page.getByRole("main").getByRole("alert")).toBeFocused();
  await expect(page.getByRole("main").getByRole("alert")).toContainText(
    "Play the saved example",
  );
  await expect(page.getByLabel("Demo access code")).toHaveValue(
    "browser-test-code",
  );
  await page.getByRole("button", { name: "Play saved example" }).click();
  await expect(page.getByRole("radio")).toHaveCount(4);
});
