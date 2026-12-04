# Checkpoint generation outside browser requests

The optional durable generation path uses Vercel Workflows in the Next.js project
to checkpoint calls to the existing FastAPI pipeline. A single HTTP request could
lose its response or reach the 90-second deadline while generating and reviewing
ten Questions. Durable generation instead permits 180 seconds overall and 75
seconds per provider call, retaining the five-call cap and every quality gate.

Completed provider calls and verified Sources are replayed from private
checkpoints; they are never reissued. Paid steps have `maxRetries = 0`, so an
uncertain call stops rather than risking a second charge. Atomic start hooks bind
a tab's submission key to one run and reject changed settings under that key.
The TypeScript SDK supports this admission operation; the inspected Python beta
did not, so orchestration lives in Next.js while validation remains in Python.

This adds persisted generation inputs/drafts/results, protected by a server-only
worker secret and an expiring read capability. The service's plan controls stored
payload retention. Learner answers and Quiz attempts still live only in browser
session storage as recorded in ADR 0002; no account or shared history is added.
The old synchronous path remains available while the prototype is evaluated.
