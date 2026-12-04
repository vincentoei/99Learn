# Issue #6 — Controlled hosted deadline verification

The outstanding AC5 verification gap is closed. This is actual Vercel execution
using the production application/frontend code with an isolated fake provider;
it does not claim a deliberately stalled real OpenRouter request.

## Observed results

| Boundary | Actual observation |
| --- | --- |
| Application deadline through hosted Next.js → FastAPI | HTTP **504**, `outcome: timeout`, no Quiz. Browser elapsed **90,338ms**; application metadata **90,001ms**. Runtime confirms fake-provider cancellation at **90,000ms**, and invocation duration **90,003ms**. |
| Platform function deadline | A fixture-only route sleeps 120s outside the application deadline. Chromium receives HTTP **504**, `FUNCTION_INVOCATION_TIMEOUT`, after **95,279ms**. Vercel invocation records show `errorCode: timeout`, duration **95,001ms**, matching the configured **95s** ceiling. |
| Interface recovery | Error receives focus. Topic, requested count **10**, **hard** Difficulty and code are retained. Retry is enabled; no candidate/partial Quiz appears. Exactly **one** outgoing generation POST; no automatic retry. |
| Public saved fallback | Follow the error's saved-example link, complete the real saved Quiz, expand Source evidence, parse both Quiz/Result downloads and reload the Result. Known all-A attempt scores **1/5 (20%)**. No additional generation request; no 390px overflow. |
| Isolation and cleanup | Only two newly created test projects were used. Both were deleted afterward; authenticated project inspection confirms not found. Production frontend/backend health pass, and the fixture-only route returns **404** on production. |

Records: [final browser result](issue-6-hosted-timeout.json),
[runtime cancellation, invocation durations, deployment config and cleanup](issue-6-hosted-timeout-runtime.json).
Visual evidence: [timeout and retained settings](screenshots/issue-6-hosted-timeout-mobile.png),
[recovered saved Result](screenshots/issue-6-hosted-timeout-recovery-mobile.png).
Both captures were opened and inspected. The code input is masked in the timeout
capture; no configured code or real provider key is in these public artifacts.

## Test construction and limits

[Preparation](../../scripts/prepare_deadline_demo.py) stages only tracked
frontend/backend files, excluding tests and credentials. Production `main.py`
is copied byte-for-byte to `application.py`; the temporary `main.py` is the
[fixture entrypoint](../../scripts/fixtures/deadline_entry.py). All copied file
hashes and the fixture hash are retained in the browser record.

The fixture calls the unchanged `create_app` with its existing transport seam:
`httpx.MockTransport` sleeps 120s and logs cancellation. Its provider key is a
nonfunctional sentinel. No transport connects to OpenRouter, and no production
credential is read or deployed. An independently generated disposable access
code is supplied only to the test backend. The frontend is unchanged except
for its normal server/build `BACKEND_URL` setting pointing to that backend.
The normal **90s** application and **95s** function configuration are unchanged.

The extra function-ceiling route exists only in the fixture entrypoint under
`scripts/`; production `backend/main.py` never imports it. It checks the
disposable access code and bypasses only the application's timeout so the
platform's actual cutoff can be observed. The test projects used production
aliases of their own; the public demo aliases were never changed.

The account does not permit automatic project expiration. Explicit deletion
was used instead, with both successful deletion and subsequent not-found checks.
These test URLs are historical evidence and no longer serve a demo.

## Actual failed attempt and correction

The [first attempt](issue-6-hosted-timeout-first-attempt.json) successfully
received the application timeout in **90,570ms** and completed saved recovery,
but its separate Playwright API client hit `read ETIMEDOUT` at **38,306ms**.
It did not establish a client-visible platform timeout. Server records still
show that invocation ending at **95,000ms** with platform `errorCode: timeout`.

The probe was changed to Chromium's same-origin `fetch` for the platform route.
The full controlled journey was rerun and passed with the measurements above.
No production behavior was changed to obtain the pass. There were two synthetic
application attempts and two platform probes, with **zero paid provider calls**.

## Reproduction

1. Run `python3 scripts/prepare_deadline_demo.py /tmp/<new-stage>` from the repo.
2. Generate a random access code into `<stage>/.demo-code`, permissions 0600.
   Deploy `<stage>/backend` to a new project named `99learn-timeout-api-<unique>`,
   setting only its server `DEMO_ACCESS_CODE`. Do not supply a real provider key.
3. Deploy `<stage>/frontend` to `99learn-timeout-web-<unique>` with server/build
   `BACKEND_URL` set to the test backend's production alias. Preserve each CLI
   deployment's `id` and `productionUrl` in `<stage>/backend-deployment.json`
   and `<stage>/frontend-deployment.json` respectively (plain objects, not the
   CLI's surrounding `deployment` envelope).
4. Run `node scripts/hosted_deadline_smoke.mjs /tmp/<new-stage>` with installed
   Playwright Chromium. It deliberately takes about 95 seconds. The script
   rejects aliases outside the test-project naming prefixes. Capture Vercel
   runtime/function-invocation logs to independently verify cancellation/cutoff.
5. Delete only the projects created for this run after retaining evidence;
   confirm both are gone. Never target the public demo projects for this test.

The probe overwrites its specifically named timeout artifacts on another run;
retain/rename existing records before reproducing. Provider availability and
model Question quality remain separate concerns. Physical-device, screen-reader
and non-Chromium coverage are unchanged. No human check is needed for this
controlled timeout verification.
