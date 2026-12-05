# agent-ready-template

A documentation skeleton that lets coding agents (Claude Code, Codex, Gemini, Cursor, ...) build features and fix bugs on their own, in new or existing codebases.

The structure came out of research into Anthropic's official guidance and AI Engineer conference talks. Claude, OpenAI Sol and Gemini then debated it over two rounds and agreed on it. The full research and debate (2026-12-05) are in [research/2026-12-05-agent-docs-structure.md](research/2026-12-05-agent-docs-structure.md). The rule behind it:

> **Commit only intent and contracts that will last. Let tests prove behaviour. Keep each task's working notes in its issue or PR.**

## Use it

New repo:

```sh
gh repo create my-app --template yushanwebdev/agent-ready-template --private --clone
```

Existing repo: copy the files in, then fill in the `TODO`s. To find them:

```sh
grep -rn "TODO" AGENTS.md docs/ .github/
```

Then delete `research/`. It explains why the template looks this way and isn't one of your project's working docs.

## What's in it

```
AGENTS.md                        Root file every agent loads. Under ~150 lines: bootstrap, fast test command,
                                 boundaries, copy-this-not-that patterns, which source wins, index of area docs
CLAUDE.md                        One line, `@AGENTS.md`, so Claude Code reads the same file
.gemini/settings.json            Points Gemini CLI at AGENTS.md (it reads GEMINI.md by default).
                                 Codex and Cursor read AGENTS.md natively
docs/product.md                  Users, core flows, non-goals, durable constraints, glossary (term → name in code)
docs/decisions/                  ADRs, only for decisions that stop harmful changes. Active vs superseded index
docs/runbooks/                   High-risk procedures that can't be automated yet
docs/_templates/area-AGENTS.md   Copy to <area>/AGENTS.md next to the code: invariants, compatibility, example to copy
.github/ISSUE_TEMPLATE/          Feature (acceptance criteria) and bug (repro, "fixed means") forms
.github/pull_request_template.md Plan, verification record, docs-kept-current checklist, sign-off
scripts/check-docs.py            CI checks: links and @imports resolve, env vars read by code are documented
                                 in .env.example, no task plans or research files are committed, and the
                                 bootstrap/verify command blocks in AGENTS.md still run
.gitignore                       Ignores .scratch/ for ephemeral research and plans
research/                        The dated research and debate behind this template (delete after use)
```

## The principles

1. **Write down only what the code can't tell an agent.** Commands, misleading code, decisions not in the repo, things you've corrected twice. Don't describe the file tree; agents read the repo.
2. **Load detail when it's needed.** A short root file, plus guidance next to the code, listed in the root so agents find it while investigating, not only when they start editing.
3. **Tests are the record of what works.** Don't keep a second checklist of passing features. It drifts.
4. **Rules that must never break go in tests, lint rules, hooks or CI.** Prose is guidance, and agents may decide it doesn't apply.
5. **The issue or PR is the task record.** Research and plans go stale fast. If they're committed, future agents grep them and treat old `file:line` claims as fact. They live in `.scratch/` (gitignored) while the agent works, and in the PR description or issue comments once someone else needs them. Before merging, promote anything lasting (an invariant, a term, a decision) into the durable docs.
6. **Name the pattern to copy.** Brownfield repos have several eras of code, and agents copy whatever is most common, which is usually the legacy one.
7. **Say which source wins.** Contracts > tests > production behaviour > prose, with a named person to escalate to, so agents don't "fix" quirks that are there on purpose.
8. **Ask for evidence.** Every PR carries the commands run, their output, and anything left unverified.
9. **Scale ceremony to the task.** A one-line fix needs no plan. A cross-module feature needs research and a reviewed plan.

## How the docs stay current

Three layers, from softest to hardest:

1. **A trigger table in `AGENTS.md`** ("Keeping these docs current"). It tells the agent which change requires which doc update ("added an env var → Bootstrap block + `.env.example`"). Agents follow specific triggers far more reliably than "keep docs up to date", and every agent reads this file at the start of every session.
2. **The same triggers as the PR checklist.** The agent has to tick or explain each one, and a reviewer can see what was skipped.
3. **CI, for what can be checked mechanically:**
   - `python3 scripts/check-docs.py check`: local links and `@imports` resolve. Every env var the code reads (`process.env.X`, `os.getenv("X")`, and other common patterns) is in `.env.example` with a comment. No committed files look like task plans, research, notes or progress logs (`PLAN.md`, `research-auth.md`, `claude-progress.txt`, anything in `.scratch/`). Files under `docs/` are exempt. A temporary file that must stay, such as a migration plan spanning several PRs, opts out with `<!-- keep-in-repo: owner=@name until=<condition> -->` in its first 5 lines. On a long autonomous run, a `progress.md` committed to the feature branch will fail the PR check until it's deleted, which is intended: delete it before merging.
   - `python3 scripts/check-docs.py run`: runs the fenced `sh bootstrap` and `sh verify` blocks in `AGENTS.md`, so a renamed or broken command fails the build. Add any services and toolchain the commands need to the `commands` job in `.github/workflows/docs-freshness.yml`.

Whether the prose is still accurate can't be checked mechanically. That stays with code review, helped by the checklist.

## Optional: enforce with Claude Code hooks

Once your verify command exists, a `Stop` hook can stop Claude from finishing until it passes. See [hooks](https://code.claude.com/docs/en/hooks). Use `.claude/rules/` with `paths:` only for Claude-specific guards on edits. Area guidance belongs in `<area>/AGENTS.md` so every agent sees it.

## Sources

- Anthropic: [Claude Code best practices](https://code.claude.com/docs/en/best-practices), [How Claude remembers your project](https://code.claude.com/docs/en/memory), [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents), [Harness design for long-running application development](https://www.anthropic.com/engineering/harness-design-long-running-apps), [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- AI Engineer: Dex Horthy, [Context Engineering for Complex Codebases](https://ai.engineer/talks/rmvDxxNubIg-context-engineering-for-complex-codebases) · Al Harris, [Spec-Driven Development](https://ai.engineer/talks/HY_JyxAZsiE-spec-driven-development-agentic-coding-at-faang) · Matt Pocock, [Software Fundamentals Matter More Than Ever](https://ai.engineer/talks/v4F1gFy-hqg-software-fundamentals-for-ai-coding) · Patrick Debois, [Context Is the New Code](https://ai.engineer/talks/bSG9wUYaHWU-context-is-new-code) · Sean Grove, [Specifications as the Source of Truth](https://ai.engineer/talks/8rABwKRsec4-specifications-are-the-new-code) · Alex Gavrilescu, [Backlog.md](https://ai.engineer/talks/zMXKhhwiCIc-backlog-md-terminal-kanban-board-managing-tasks)
