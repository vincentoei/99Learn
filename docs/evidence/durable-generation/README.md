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

Production deployments, temporary-project cleanup and the one bounded live
provider attempt are recorded when observed. Fixture evidence is not a claim
about live Question quality.
