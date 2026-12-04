# Keep self-study quiz state in the browser

99Learn's MVP is an anonymous self-study tool: the browser session holds the
generated quiz, answer key, and learner selections, and TypeScript calculates
the score deterministically. We chose this over server-persisted attempts
and secure examination behavior to keep the three-screen app achievable
within the 20-hour build, with exports and saved examples providing the
agreed continuity. Correctness stays hidden in the interface until submission,
but a learner can inspect the answer key with browser developer tools; this
trade-off is accepted for self-study.
