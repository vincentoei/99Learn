# Durable generation prototype

The prototype is opt-in at `/quiz?generation=durable`; the normal synchronous
path remains available. It uses the real Vercel Workflow SDK, private FastAPI
steps and the existing generation/validation pipeline. No unreviewed Questions
are returned by public job status endpoints.

## Controlled verification

[Local checks](local-checks.json) cover API/contract validation, one paid call per
step, serialized checkpoint replay, source-date caching, authentication, duplicate
admission, browser reload, expired jobs, reconnect, server restart, bounded calls
and an uncertain checkpoint reply. The slow case delayed each of three synthetic
provider calls by 35 seconds; it completed beyond 90 seconds after a reload.
The restart case found the finished job and reused its submission key without
another provider call. An uncertain step stopped after exactly one fixture call.

[Hosted fixture evidence](hosted-fixture.json) uses two isolated Vercel projects
and the same application code with only the provider replaced. It completed in
117.387 seconds, survived browser reload, reused the duplicate key, and passed
Quiz/Result/evidence/export checks. It made three synthetic provider calls and
zero paid calls. The [progress screenshot](hosted-fixture-progress-mobile.png)
and [Result screenshot](hosted-fixture-result-mobile.png) were inspected.

## Boundaries

Jobs allow 180 seconds overall and 75 seconds per provider call. The five-call
cap, model settings, evidence gates, current-market 90-day policy and explicit
five-Question acceptance remain unchanged. Paid steps have no automatic retries.
Submission keys are claimed atomically by the workflow service. A separate worker
secret protects private checkpoints; a run-scoped capability permits status reads
for 24 hours. No provider key or demo code is persisted in browser job state.
Provider reasoning text is not retained in checkpoints. Learner answers still
live only in browser session storage.

A crashed or cancelled in-flight provider call may still incur a charge; the
prototype stops rather than reissuing uncertain paid work. Service retention and
account-wide spending caps remain distinct from per-job limits. Same-tab reload
is supported; accounts and shared cross-device history are not added.

## Runtime and integration

The pinned TypeScript Workflow SDK 5.9.0 requires Node 22.13 or later; this repo
uses 22.23.5. The inspected Python beta lacked atomic admission, so TypeScript
owns durable orchestration while Python owns generation and validation. The
private backend replays completed responses to preserve the existing pipeline
and checkpoints Source verification so that replay does not redo web lookups.
The synchronous endpoint retains its 90-second deadline.

The dependency lockfile received compatible transitive security updates. The
SDK currently includes CLI dependencies with remaining audit advisories; no
forced major SDK downgrade was applied. The prototype does not expose its CLI.
Production readiness is not inferred from a clean audit or from fixture success.

## Production outcome

Runtime commit `3cb0762` is deployed to both production projects. The prototype
is available at <https://99learn-web.vercel.app/quiz?generation=durable>.
[Release metadata](release.json) records deployment IDs and runtime hashes.

The single authorized [live check](live-current-ten.json) used the original
Singapore private residential prices request: ten Questions, easy, Singapore,
current markets. It made four paid calls, survived browser reload, reused the
same job on duplicate admission, and returned its result through a short status
request. The pipeline took 67.652 seconds; browser observation took 72.903 seconds.
Review rejected the Source context (`source_context` / `review_rejected`): the
passages did not establish matching geography, property segment, metric and
Reporting period. No Quiz was published. The browser probe therefore records
`failed`; this is not a successful ten-Question generation. There was no timeout
and no additional live attempt. The source-quality problem remains unresolved.

[Before](budget-before-live.json) and [after](budget-after-live.json) key usage
increased by US$0.06077725. The US$2.50 cap is unchanged, with approximately
US$0.57837 remaining. [Public production checks](hosted-public.json) passed all
three saved examples at mobile and desktop sizes, including Result, evidence,
exports, reload, access-code enforcement and client asset secret checks. Those
checks made no generation calls. An earlier check during deployment promotion
timed out waiting for an example button; the full post-promotion run passed.

After explicit user approval, both temporary fixture projects
`99learn-jobs-api-140941` and `99learn-jobs-web-efa526` were deleted with Vercel's
named-confirmation command. A subsequent project listing confirmed their absence
and retained `99learn-api` and `99learn-web`. Fixture evidence demonstrates the
background workflow beyond 90 seconds; it does not establish live Question quality.

## Subsequent diagnosis

The [checkpoint diagnosis and authorized follow-up](../current-ten-diagnosis/README.md)
proved that the original model review approved the draft but deterministic
Source-context checks rejected it. A prompt-policy correction is deployed. The
new live attempt still failed quality review; ten-Question success remains
unverified. See that record for the current reconciled budget and deployment.
