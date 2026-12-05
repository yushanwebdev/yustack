---
name: release
description: Open the pull request with its evidence, get human sign-off, release, and record what must outlast the task. Use only when the user types /release or asks in words to open the PR or release. Don't use on your own initiative after finishing a build or review, because it publishes work.
disable-model-invocation: true
---

# Release

## 1. Check it is ready

- The working tree is clean and the branch is not the default branch.
- The `sh verify` block in `AGENTS.md` passes now. Run it; an earlier pass does not count.
- Review findings are fixed, or the user has accepted each open one.

If any of these fails, stop and say which.

## 2. Open the pull request

If `.github/pull_request_template.md` does not exist, copy
[assets/pull_request_template.md](assets/pull_request_template.md) there. Write the PR body from the
template:

- Verification record: the commands you ran and their real output.
- Acceptance criteria not verified, and why.
- Merge danger: whether the change can be undone, and what it touches if it goes wrong.

Show the user the body, then open the PR on their yes.

## 3. Get sign-off

List what needs a person: each 'human review' row in the `## Rules` table that this change touches,
plus the merge itself. Wait for the user. Merge or deploy only when the user tells you to in this
session.

## 4. Release

If `docs/runbooks/` has a runbook for this procedure, follow it step by step and report each
expected result.

If you are doing a risky procedure by hand and no runbook exists, first ask whether it can be a
script or CI job. If it can, write that. If it cannot yet, copy
[assets/runbook.md](assets/runbook.md) to `docs/runbooks/<procedure>.md`, fill it in from what you
do, and add its line under `## Read when` in `AGENTS.md`.

## 5. Close the task

- Run the issue's signal against the released change and report the result.
- Move anything lasting from the PR and `.scratch/` into the durable docs: a term into the glossary,
  a decision into an ADR, a surprise into `## Gotchas`.
- Delete this task's files in `.scratch/`.

Done when the issue's signal passes on the released change, or you have reported why it cannot be
checked.
