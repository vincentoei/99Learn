# 99Learn

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Issue #2 specifies Next.js, TypeScript, Tailwind CSS, Framer Motion,
FastAPI and Pydantic. Vercel is the intended deployment target.

## Users

99 Group employees learning property industry knowledge through self-study.

## Product Purpose

Generate a five-Question easy English Quiz about timeless property valuation
fundamentals, complete a Quiz attempt, and inspect its Result and Evidence passages.

## Capabilities and Constraints

This first slice supports one representative Topic. Retrieved excerpts support
answers; model prose is not evidence. Model review is fallible. The shared demo
code gates paid generation in FastAPI. State and deterministic Score calculation
stay in the current browser session. The answer key is browser-inspectable by
accepted self-study design. No database or employee account.

## Accessibility & Inclusion

Keyboard operation, visible focus, narrow-screen layouts, reduced motion, and
explicit loading and failure states are required by the parent specification.

## Evidence on Hand

Actual integration records live in docs/evidence/. Synthetic provider fixtures
are test data, never evidence of a live integration. No human review is claimed.
