---
name: cross-review
description: Review a diff against its work file in docs/work/ from outside the session that wrote it, keeping only findings backed by evidence. Use after a change is built and before it is released, in a fresh session and where possible with a different vendor's model from the author's.
---

# Cross-review

The author cannot judge its own work. This review is only worth running from outside.

## 0. Check you are outside

If this session wrote the code under review, say so and stop: ask the user to run the review in a
fresh session with another model, or start a subagent that receives the diff and the work file and none
of this conversation.

## 1. Gather the inputs

- The diff from the base branch: `git diff <base>...HEAD`.
- The work file in `docs/work/`: outcome, signal, acceptance criteria, plan, risks, evidence.
- The `## Rules` table in `AGENTS.md`.

Done when you have all three, or have told the user which is missing.

## 2. Check it against the work file

For every acceptance criterion: is it implemented, and is there a check that would fail if it broke?
For every risk in the plan: is it covered? For every line of evidence: rerun the command and
compare.

Done when each criterion and risk is marked met, unmet or untested.

## 3. Try to break it

Run the code. Feed it the inputs the plan's attacking field named, the boundaries of each new input,
and the states the diff assumes cannot happen. Check each row of the rules table against the diff.

Keep a finding only when a run reproduces it or a line in the diff shows it. Leave style out: the
linter owns that.

## 4. Report

List findings most severe first. Each one has the file and line, what happens, and the evidence (the
command and its output). End with one verdict: ready, ready after the listed fixes, or not ready.

Write the report under `## Review` in the work file, with the date and the model that reviewed.
When fixes follow, the next review adds a new dated entry below the old one.

Done when the Review section holds the findings and the verdict.

## 5. Turn a repeat into a rule

If a finding is a mistake that has been made in this repo before, add a row to `## Rules` in
`AGENTS.md` with what will enforce it, and say which level you chose: design, types, lint or test.
Prose is the last resort.

Done when every repeated mistake found has a rule row and an enforcer.
