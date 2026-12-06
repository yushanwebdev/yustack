---
name: deepen
description: Turn a work file in docs/work/ into a plan that a leading practitioner would respect, checked from several fields and by a red team, with an outside check that proves the result. Use after the work file exists and before code, for anything larger than a small change.
model: opus
effort: high
---

# Deepen

Make the work deeper, not bigger. The output is the Plan section of the work file.

## 1. Restate the work as verbs

Read the work file in `docs/work/` (ask which, if more than one is open). Rewrite the thing to build as what it must do for whom, under what limits. 'A settings
page' becomes 'let an admin change billing details without breaking active subscriptions'.

Done when the restatement names an actor, an action and a constraint.

## 2. Ask the four questions

Answer each from the repo and your own knowledge before asking the user anything.

1. What would a top practitioner in this field do here that the work file does not ask for?
2. What is the rawest material they would start from, in place of what has been summarised already?
3. Which specific methods and tools would they use?
4. What, other than you or the user, would show the result is right?

Done when each answer names something concrete: a file, a dataset, a tool, a command.

## 3. Bring in other fields

Name two to four fields that bear on the work beyond the obvious one, and one whose job is to attack
it (security review, load testing, an accessibility audit, a hostile user). For each field, do what
that field does to the design: run its analysis, apply its method. Adopting its voice adds nothing.

Keep only findings that change the design. Done when each field has either changed the plan or been
dropped with a reason.

## 4. Raise the target

Propose a measurable target harder than the one asked for (200 ms where 5 s was requested), and say
what it would take. The user accepts it or sets another.

## 5. Settle open choices

A choice an experiment can decide gets a throwaway prototype, and the result decides it. A product or
preference choice goes to the user, with your recommendation first.

Done when no step of the plan depends on an unmade choice.

## 6. Write the plan into the work file

Replace the placeholder under `## Plan` in the work file with these parts, under these headings.
Every choice, step and risk gets an id (`C1`, `S1`, `R1`) so a reader can point at it, and the ids
never change once written: a dropped item keeps its number and says 'dropped'.

```markdown
### Approach
One paragraph: how the outcome will be reached.

### Choices
#### C1: The choice, as a statement
- **Chosen**: what the plan does.
- **Why**: the evidence, such as a prototype result or a constraint.
- **Alternatives**: what was turned down, each with its reason.
- **If reversed**: which steps and risks change.

### Steps
#### S1: A vertical slice
- **Does**: what exists once it is done.
- **Check**: the command or observation that passes or fails.
- **Depends on**: ids of the choices and steps it rests on.

### Risks
#### R1: What could go wrong
- **Found by**: the field or reviewer that found it.
- **Cover**: the step or check that deals with it.

### Outside check
From question 4.

### Target
From step 4.
```

A choice that only the user can make gets a `- **Status**: needs you` line, with your
recommendation under Chosen.

If the design changed an acceptance criterion or the scope, edit those sections too, and tell the
user what changed.

Done when the user has read the plan and no step depends on an unmade choice.

## 7. Record what must outlast the task

- A decision whose reasoning must stop a future change (compliance, data compatibility, an obvious
  alternative tried and rejected): copy [assets/ADR.md](assets/ADR.md) to
  `docs/decisions/ADR-NNNN-short-title.md` and fill it in.
- A module that now has rules of its own (invariants, compatibility obligations, an example to copy):
  copy [assets/area-AGENTS.md](assets/area-AGENTS.md) to `<area>/AGENTS.md`.

For each file created, add a line under `## Read when` in the root `AGENTS.md`, when one exists,
worded by when to read it. Routine choices need neither file.

Done when every decision from this session that a future agent could wrongly undo is recorded, and no
new file contains a `TODO`.
