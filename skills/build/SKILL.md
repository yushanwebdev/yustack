---
name: build
description: Implement a bug fix or feature check-first, in small verified slices, and keep the repo's agent docs true. Use when writing or changing code. On a repo with no AGENTS.md it also creates the agent docs and doc checks.
---

# Build

## 0. First run in this repo

If the repo root has no `AGENTS.md`, read [FIRST-RUN.md](FIRST-RUN.md) and do it before step 1.

## 1. Find the work file and classify the task

Find the task's work file in `docs/work/` and set its `status` to `building`. A small change needs
none. For a bug or feature that has none, ask the user for the acceptance criteria and record them:
with the outcome skill if it is installed, otherwise in a new `docs/work/NNN-short-title.md` with
Outcome, Signal and Acceptance criteria sections.

Pick one path and say which:

- **Bug**: something that worked, or should, does not.
- **Feature, criteria clear**: the work file has acceptance criteria you can check.
- **Feature, design open**: a question such as which layout or which interaction is undecided.
- **Small change**: a one-line fix, a rename, copy. Skip to step 3.

## 2. Write the check first

- **Bug**: a check that reproduces the defect. If you cannot reproduce it, stop and report what you tried.
- **Feature, criteria clear**: take one acceptance criterion and write a check for it.
- **Feature, design open**: build a throwaway prototype that answers the question, get the user's
  decision, delete the prototype, then continue as criteria clear.
- **Visual result**: the check is a screenshot of the running app compared with the mockup.

Done when the check fails, and fails for the reason you expect.

## 3. Build the thinnest slice that passes

Make the smallest end-to-end change that turns the check green. Then take the next criterion and
return to step 2. Before any action the `## Rules` table in `AGENTS.md` marks 'human review', stop
and ask.

Done when every acceptance criterion has a passing check.

## 4. Prove it

Run the real thing: start the app and use the feature, or call the endpoint and read the response.
Then run the `sh verify` block from `AGENTS.md`.

Write the result under `## Evidence` in the work file: for each acceptance criterion, the command
and the relevant output, then anything you could not verify. Tick the criteria that passed.

Done when the Evidence section holds real output, not a summary of it.

## 5. Keep the docs true

Check your diff against this list and make each edit that applies, in the same change:

| If your change… | Edit |
|---|---|
| adds or renames a setup step, service, or a run, test, lint or typecheck command | the command blocks in `AGENTS.md` |
| adds an env var | `.env.example`, with a comment saying what it does |
| hit something that cost time and the code does not show | `## Gotchas` in `AGENTS.md` |
| repeats a mistake that has happened before | a row in `## Rules`, with what enforces it; enforce by design, types, lint or test before prose |
| leaves two ways of doing the same job in the repo | paste [assets/patterns.md](assets/patterns.md) into `AGENTS.md` and name the one to copy |
| found tests, docs and production behaviour in conflict | paste [assets/precedence.md](assets/precedence.md) into `AGENTS.md` |
| makes a line in any agent doc untrue | fix or delete that line |

Done when `python3 scripts/check-docs.py check` prints 'Doc check passed'.
