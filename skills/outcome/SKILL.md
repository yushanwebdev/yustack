---
name: outcome
description: Turn an idea, request or task into the outcome behind it, with a signal that shows it is met, and record it as an issue. Use at the start of any piece of work, before design or code, and when setting a standing goal such as 'keep the app crash-free'.
---

# Outcome

A task is the user's best guess at how to get a result. Find the result, then write it down where the
rest of the work can read it.

## 1. Find the outcome

Ask what should be true once this is done, and what the user wants to happen next after that. Ask one
question at a time, each with your recommended answer so the user can accept it in a word. Read the
repo and `docs/product.md` first, and skip any question they already answer.

Done when you can state the outcome in one sentence and the user agrees with it.

## 2. Name the signal

Name what will show the outcome is met, other than you or the user saying so: a test, a command's exit
code, a metric, a screenshot against a mockup. Prefer something an agent can run.

Done when the signal is a command or an observation with a pass and a fail.

## 3. List what the work needs

List the access, data and tools an agent needs to reach the outcome alone: logs, a staging URL, seed
data, credentials the user must supply. Mark each as present or missing.

Done when every missing item has an owner.

## 4. Record the issue

Draft the issue with these headings, show it to the user, and create it only on their yes.

- **Outcome**: the sentence from step 1.
- **Signal**: from step 2.
- **Acceptance criteria**: each one checkable, each one a slice a user could see.
- **Out of scope**: what this deliberately leaves out.
- **Needs**: from step 3.

Use the repo's tracker: `gh issue create` when the remote is GitHub, otherwise the tracker the user
names, otherwise `.scratch/issues/<slug>.md`.

For a standing outcome ('keep X true'), add **Recurring check**: what runs, how often, and what
starts work when it fails.

## 5. Keep the product doc true

`docs/product.md` holds what the code cannot show: users, core flows, non-goals, durable constraints,
glossary. If it does not exist, create it from [assets/product.md](assets/product.md), filling only
the sections this conversation answered and deleting the rest.

Then add what this conversation changed: a new domain term (with its name in code), a non-goal, a
core flow, a constraint. If the repo has an `AGENTS.md` with a `## Read when` section and no line for
this doc, add one worded by when to read it.

Done when every term, non-goal, flow and constraint agreed in this conversation is in the doc, and the
doc has no `TODO`.
