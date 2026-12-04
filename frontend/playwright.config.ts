import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/browser",
  fullyParallel: false,
  use: { baseURL: "http://127.0.0.1:3000", trace: "retain-on-failure" },
  webServer: [
    {
      command:
        "uv run --no-env-file --directory ../backend python -m uvicorn tests.browser_server:app --host 127.0.0.1 --port 8000",
      url: "http://127.0.0.1:8000/api/health",
      reuseExistingServer: false,
      env: {
        GENERATION_JOB_SECRET:
          "browser-fixture-job-secret-long-enough-for-hmac",
      },
    },
    {
      command: "npm run dev",
      url: "http://127.0.0.1:3000",
      reuseExistingServer: false,
      env: {
        BACKEND_URL: "http://127.0.0.1:8000",
        GENERATION_JOB_SECRET:
          "browser-fixture-job-secret-long-enough-for-hmac",
      },
    },
  ],
});
