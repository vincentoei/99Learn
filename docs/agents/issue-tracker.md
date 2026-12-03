# Issue tracker: GitHub

Issues and specs live in GitHub Issues for `vincentoei/99Learn`.
Use the `gh` CLI with `--repo vincentoei/99Learn`.

## Conventions

- Create issues with a clear title and a body passed through
  `--body-file` for multiline content.
- Read issues with `gh issue view <number>`.
- List issues with `gh issue list`, filtering by state and labels.
- Apply or remove labels with `gh issue edit <number>`.
- Link child issues using GitHub sub-issues when available.
  Otherwise, add `Part of #<parent>` to each child and a task list
  to the parent.
- Record blockers using native issue dependencies when available.
  Otherwise, add `Blocked by: #<number>` to the issue body.
  Work is unblocked when every blocker is closed.
- When resolving an issue, record the outcome before closing it.
- Before the first issue creation in a session, verify the target
  with `gh repo view --json nameWithOwner`.

## Skill operations

“Publish to the issue tracker” means create a GitHub issue.
“Fetch the relevant ticket” means read the referenced GitHub issue.

## Pull requests as a triage surface

**PRs as a request surface: no.**
