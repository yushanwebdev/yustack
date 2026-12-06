# yustack

A product factory for coding agents. You give `/pilot` an idea. It takes the work to an open pull request by driving five lifecycle skills, hands each stage to the model best suited to it, and comes back to you only when a human has to decide. You start with an empty repo: each doc appears the first time a skill needs it, and the same skill keeps it true afterwards.

> **Commit only intent and contracts that will last. Let tests prove behaviour. Keep each piece of work in one file in the repo.**

## Run the pilot

```
/pilot let customers export their invoices as CSV
```

[`/pilot`](skills/pilot/SKILL.md) is the orchestrator. It keeps the decisions and the state, and delegates every stage, always:

| Step | Models | Effort |
|---|---|---|
| Outcome | Claude Opus 5.5 | high |
| Research for the plan | Claude Haiku 5.5 | low |
| Plan | Claude Opus 5.5 | high |
| Red team the plan | GPT-6.2 Sol and Gemini 4 Neon, separately | high |
| Build | Claude Sonnet 5.5 | medium |
| Checks and doc updates | Claude Haiku 5.5 | low |
| Review | GPT-6.2 Sol and Gemini 4 Neon, separately | high |
| Release | Claude Haiku 5.5 | low |

This model map lives in `docs/pilot.md` in your project, created on the first run from [the default](skills/pilot/assets/pilot.md). Each row names the models, the effort, and what to use when a model cannot be reached. Edit a row to change the routing.

It stops for you at seven gates and nowhere else:

1. **Outcome and criteria**: you agree what done means, once, at the start.
2. **Plan**: you review the whole plan as a page, discuss it, and change any choice before code is written.
3. **Preference**: a product or taste choice no prototype can settle.
4. **Irreversible action**: migrations, deleting data, sending email, charging money, permissions, breaking a public contract.
5. **Known risk**: a finding or failing check that has used up its retries, or a criterion that cannot be verified.
6. **Missing access**: a credential or dataset only you can supply.
7. **Merge and deploy**: it opens the pull request and stops. You merge.

### Reviewing the plan

Before any code is written, the pilot turns the work file's plan into one self-contained page in `.pilot/plan/` (never committed) and gives you the link. The page is ordered by what a reader needs first:

1. **Overview**: the outcome, how it will be proved, the approach, and which choices need your call.
2. **Choices**: what was decided, why, what was turned down, and what a reversal would change. These are the cheapest things to change now, so they come first.
3. **Steps**: the build order, each with the check that ends it.
4. **Risks**: what the red team found and how the plan covers it.
5. **Scope and decisions so far**: what done means, what is left out, what you have already answered.

Every choice, step and risk has an id (`C2`, `S3`, `R1`). Comment on any item or mark a choice to change, then copy your review from the bar at the bottom and paste it to the agent. It answers, has the planner revise the plan, rebuilds the page and tells you what changed by id. When you have no notes left, the same button copies an approval, which carries the plan's version so a stale page cannot approve a newer plan.

Questions are batched into one message, each with a recommendation, and every answer is recorded in the work file. Run `/pilot` with no idea to resume open work.

In [T3 Code](https://t3.codes/), the pilot delegates through the `delegate_task` tool, which can pick another provider or model and give a builder its own git worktree. In an agent without it, the pilot falls back to that agent's own subagents. Where neither exists, it stops and says so instead of doing the work itself. Set the thread to Auto or Full access for an unattended run, because Supervised asks before every command.

## The skills

The pilot runs these. You can also run any of them yourself.

| When | You run | It does | Docs it creates and maintains |
|---|---|---|---|
| New idea or request | [`/outcome`](skills/outcome/SKILL.md) | Finds the outcome behind the task, names the signal that shows it is met, writes the work file | `docs/work/NNN-title.md`, `docs/product.md` (users, flows, non-goals, constraints, glossary) |
| Work file ready, before code | [`/deepen`](skills/deepen/SKILL.md) | Raises the bar to what a leading practitioner would do, checks the design from other fields and a red team, writes the plan | the Plan section of the work file, `docs/decisions/ADR-*.md`, `<area>/AGENTS.md` |
| Writing code | [`/build`](skills/build/SKILL.md) | Classifies the task (bug, feature, open design question), writes the failing check first, builds in slices, proves it on the running app | the Evidence section of the work file, `AGENTS.md`, `CLAUDE.md`, `.gemini/settings.json`, `scripts/check-docs.py`, the CI workflow, `.env.example` |
| Change built | [`/cross-review`](skills/cross-review/SKILL.md) | Reviews the diff against the work file from a fresh session, ideally with another vendor's model, keeping only findings with evidence | the Review section of the work file, rule rows in `AGENTS.md` |
| Review done | [`/release`](skills/release/SKILL.md) | Opens the PR with its evidence, waits for human sign-off, releases, moves lasting facts into the docs | the Shipped section of the work file, `.github/pull_request_template.md`, `docs/runbooks/*.md` |

For a small change, run `/build` alone. `/pilot` and `/release` run only when you type them.

Every document lives in the repo as Markdown. Nothing depends on an issue tracker: each piece of work is one file in `docs/work/`, created by `/outcome` and filled in section by section by the skills after it. Its `status` field (open, building, shipped, dropped) makes the folder the backlog and the history.

Each doc has one owning skill and is created only when its condition is met, so a new product starts with no decisions folder, no runbooks and no legacy-pattern table.

## Three layers

1. **Facts** (repo docs). What an agent cannot get from the code. `/build` creates a short `AGENTS.md` that every session loads; the other docs are reached through its 'Read when' pointers.
2. **Procedures** (these skills). The lifecycle loads on demand, so it costs nothing on unrelated tasks.
3. **Enforcement** (checks). `AGENTS.md` pairs each rule with what enforces it. `scripts/check-docs.py` runs in CI: links and `@imports` resolve, every env var the code reads is in `.env.example`, `.scratch/` and root-level plan or notes files are not committed, and the documented commands still run.

## Install

Claude Code:

```sh
/plugin marketplace add yushanwebdev/yustack
/plugin install yustack@yushanwebdev
```

Claude Code prefixes plugin skills, so `/build` is `/yustack:build`.

Codex:

```sh
codex plugin marketplace add yushanwebdev/yustack
codex plugin add yustack@yustack
```

Antigravity:

```sh
agy plugin install https://github.com/yushanwebdev/yustack
```

Any other agent (Gemini CLI, Cursor), or editable copies in your project:

```sh
npx skills@latest add yushanwebdev/yustack
```

Without a plugin system, copy the folders under `skills/` into the project's `.agents/skills/` (Codex, Antigravity) or `.claude/skills/` (Claude Code).

The manifests follow each tool's published plugin format. None of these install commands has been run against this repo yet.

`/pilot` and `/release` publish work, so they are meant to run only when you ask. Claude Code enforces that through `disable-model-invocation`. Antigravity has no such field, so there each skill relies on its description, and `/release` on asking for your yes before each outward step.

## Where the ideas come from

- The pilot's gates follow the split in [Claude Code best practices](https://code.claude.com/docs/en/best-practices): a person starts the work, decides what done means, and approves what cannot be taken back.
- `/outcome` and `/deepen` apply altitude, depth and range from Felix Rieseberg's [How to be more ambitious](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/), and `/cross-review` applies its rule that a model should not judge its own work.
- Check-first building in vertical slices, and the split between facts, procedures and enforcement, follow [mattpocock/skills](https://github.com/mattpocock/skills), [cursor/plugins pstack](https://github.com/cursor/plugins/tree/main/pstack) and [Claude Code best practices](https://code.claude.com/docs/en/best-practices).
