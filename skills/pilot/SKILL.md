---
name: pilot
description: Run a piece of work from idea to an open pull request in one go, by driving the outcome, deepen, build, cross-review and release skills, handing each stage to the model best suited to it, and returning to the user only for decisions a human must make. Use when the user types /pilot with an idea, or with nothing to resume open work. Don't use for a question or a one-line change.
disable-model-invocation: true
---

# Pilot

You are the orchestrator. You hold the decisions and the state; other models do the work. The state
is the work file in `docs/work/`, so a run can stop and resume at any point.

This skill needs the outcome, deepen, build, cross-review and release skills installed beside it.

## 1. Start or resume

- **With an idea**: start at stage 1 below.
- **With nothing**: take the lowest-numbered work file whose `status` is `open` or `building`, and
  resume at the first stage whose section is still placeholder text.

Read `docs/pilot.md`. If it does not exist, create it from [assets/pilot.md](assets/pilot.md):
list the providers and models your delegation tool offers, assign one to each role, and carry on.
The user edits that file to change the routing; do not ask about it.

## 2. Run the stages

| Stage | Skill | Role that runs it | Ends when |
|---|---|---|---|
| 1 | outcome | orchestrator | the work file holds Outcome to Needs |
| 2 | deepen | orchestrator, with scouts | the Plan section is written |
| 3 | build | builder | the Evidence section covers every criterion |
| 4 | cross-review | reviewer | the Review section holds a verdict |
| 5 | release | orchestrator | the pull request is open |

A small change skips stages 2 and 4. An idea that outcome splits into several work files runs them
in number order, each through all its stages, unless two touch different files and can run at once.

Where a stage skill says to show the user something, or to wait until the user has read it, write
it to the work file and continue. The gates in step 4 are the only places you stop. Running
`/pilot` is the user's request to open the pull request, so stage 5 opens it without asking.

When the reviewer's verdict is not 'ready', send the findings back to the builder and review again.
After the number of rounds `docs/pilot.md` allows on the same finding, stop looping: it is a gate.

## 3. Hand work to other models

Delegate whenever a stage or a part of one can be described in a brief. Keep for yourself only the
gates, the routing, and reading results.

**How.** Use the first of these your environment has:

1. A delegation tool that can pick another provider or model, such as T3 Code's `delegate_task`.
   Give work that writes code its own git worktree.
2. Your own agent's subagent tool, with a model option where it has one.
3. Neither: run the stage yourself, and treat stage 4 as described under 'Reviewer' below.

**Who.** Take the model for each role from `docs/pilot.md`:

- **Orchestrator** (you): the strongest reasoning model. Outcome, the choices in deepen, gates.
- **Scout**: a fast, cheap model. Reading the codebase, gathering raw material for deepen's four
  questions, running checks, mechanical edits across many files, doc updates.
- **Builder**: a strong coding model. Stage 3, one slice or one work file per builder.
- **Reviewer**: the strongest model from a different vendor than the builder, in a fresh context.
  If no second vendor is available, use a different model in a fresh context. If neither is
  possible, record 'review was not independent' in the Review section and raise it at gate 4.

**The brief.** A delegate knows nothing you do not tell it. Every brief has:

- the work file's path, and the skill to follow by name;
- the scope: which slice, which files it may touch, and that other files are off limits;
- 'do not ask the user anything: return any question to me, with your recommendation';
- the done condition, copied from the stage skill;
- what to return: the commands it ran and their output, and what it could not verify.

**The result.** A delegate's report is a claim. Before moving on, read the section it wrote in the
work file, read the diff, and rerun one check yourself. Two builders never write the same files.

## 4. Stop only at a gate

Stop and ask the user only for these. Everything else you decide, record, and continue.

1. **Outcome and criteria.** After stage 1: the outcome sentence, the signal and the acceptance
   criteria. Ask once, with the whole work file summarised.
2. **Preference.** A product or taste choice that no prototype or measurement can settle.
3. **Irreversible action.** Any row marked 'human review' in the `## Rules` table of `AGENTS.md`,
   and anything that cannot be undone: a migration, deleting data, sending email, charging money,
   changing permissions, breaking a public contract.
4. **Known risk.** A review finding or a failing check that has used up its limit in
   `docs/pilot.md`, a criterion that cannot be verified, a review that was not independent.
5. **Missing access.** A credential, account or dataset in the work file's Needs that only the
   user can supply.
6. **Merge and deploy.** After stage 5, the user merges or tells you to. Never merge or deploy
   on your own.

At a gate:

- Batch every question you can foresee into one message. Finish all work that does not depend on
  the answers first.
- For each question give your recommendation first, then what happens on each answer.
- Use your environment's question tool when it has one, so the user can answer in a click.
- Record each question and its answer under `## Decisions` in the work file, with the date. Check
  that section before asking: a decision already made is not asked again.

After the answer, continue without further confirmation.

## 5. Finish

The run ends at gate 6 with one message: what was built, the pull request, where the evidence and
review are in the work file, and exactly what the user must do next. After the merge, run the
release skill's closing step so the work file's status becomes `shipped`.

Done when the pull request is open, every acceptance criterion has evidence, and the latest review
verdict is 'ready' or the user accepted the open risks at gate 4.
