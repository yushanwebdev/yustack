# yustack

Five skills that take a piece of work through the software lifecycle and create the repo's agent docs as they go. You start with an empty repo. Each doc appears the first time a skill needs it, and the same skill keeps it true afterwards.

> **Commit only intent and contracts that will last. Let tests prove behaviour. Keep each task's working notes in its issue or PR.**

## The skills

| When | You run | It does | Docs it creates and maintains |
|---|---|---|---|
| New idea or request | [`/outcome`](skills/outcome/SKILL.md) | Finds the outcome behind the task, names the signal that shows it is met, writes the issue | `docs/product.md` (users, flows, non-goals, constraints, glossary) |
| Issue ready, before code | [`/deepen`](skills/deepen/SKILL.md) | Raises the bar to what a leading practitioner would do, checks the design from other fields and a red team, writes the plan into the issue | `docs/decisions/ADR-*.md`, `<area>/AGENTS.md` |
| Writing code | [`/build`](skills/build/SKILL.md) | Classifies the task (bug, feature, open design question), writes the failing check first, builds in slices, proves it on the running app | `AGENTS.md`, `CLAUDE.md`, `.gemini/settings.json`, `scripts/check-docs.py`, the CI workflow, `.env.example` |
| Change built | [`/cross-review`](skills/cross-review/SKILL.md) | Reviews the diff against the issue from a fresh session, ideally with another vendor's model, keeping only findings with evidence | Rule rows in `AGENTS.md` |
| Review done | [`/release`](skills/release/SKILL.md) | Opens the PR with its evidence, waits for human sign-off, releases, moves lasting facts into the docs | `.github/pull_request_template.md`, `docs/runbooks/*.md` |

For a small change, run `/build` alone. `/release` runs only when you type it.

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

`/release` publishes work, so it is meant to run only when you ask. Claude Code enforces that through `disable-model-invocation`. Antigravity has no such field, so there the skill relies on its description and on asking for your yes before each outward step.

## Where the ideas come from

- `/outcome` and `/deepen` apply altitude, depth and range from Felix Rieseberg's [How to be more ambitious](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/), and `/cross-review` applies its rule that a model should not judge its own work.
- Check-first building in vertical slices, and the split between facts, procedures and enforcement, follow [mattpocock/skills](https://github.com/mattpocock/skills), [cursor/plugins pstack](https://github.com/cursor/plugins/tree/main/pstack) and [Claude Code best practices](https://code.claude.com/docs/en/best-practices).
- [research/2026-12-05-agent-docs-structure.md](research/2026-12-05-agent-docs-structure.md) records the research behind the original docs template that these skills grew out of.
