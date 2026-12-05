# Research: how to structure product docs so coding agents can work on their own

**Date:** 2026-12-05
**Question:** What document structure lets coding agents build features and fix bugs autonomously, especially in existing (brownfield) codebases?
**Method:**
1. Claude (Opus 5.5) read Anthropic's official articles and docs, scraped with Firecrawl.
2. It read AI Engineer conference talks through the AI Engineer MCP, using metadata search and then each talk's transcript.
3. It drafted a proposal from that reading.
4. The proposal went through a two-round debate with OpenAI Sol (gpt-6.2-sol) and Gemini 4 Neon, which ended in agreement.

All sources were retrieved on 2026-12-05.

> This folder explains why the template looks the way it does. It isn't part of the template's
> working docs, so delete `research/` after creating a project from the template.

---

## 1. Sources

### Anthropic (official)

| Source | Main points used |
|---|---|
| [Claude Code best practices](https://code.claude.com/docs/en/best-practices) | What belongs in CLAUDE.md; hooks for rules that must never break; spec files; verification; checklist for unattended runs |
| [How Claude remembers your project](https://code.claude.com/docs/en/memory) | Under 200 lines per file; `@imports`; subdirectory files load on demand; path-scoped rules |
| [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | Smallest set of high-signal tokens; "right altitude"; just-in-time retrieval; structured notes |
| [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) | Feature list in JSON; progress file + git log + `init.sh`; one feature at a time |
| [Harness design for long-running application development](https://www.anthropic.com/engineering/harness-design-long-running-apps) | Product-level specs; "sprint contracts"; separate evaluator; handoffs through files |
| [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) | Under 500 lines; progressive disclosure; references one level deep |

### AI Engineer talks

| Talk | Main points used |
|---|---|
| Dex Horthy (HumanLayer), [Context Engineering for Complex Codebases: Research, Plan, Implement](https://ai.engineer/talks/rmvDxxNubIg-context-engineering-for-complex-codebases) | Docs go stale; research generated fresh from code per task; review effort goes on research and plan |
| Al Harris (Amazon Kiro), [Spec-Driven Development](https://ai.engineer/talks/HY_JyxAZsiE-spec-driven-development-agentic-coding-at-faang) | Persistent spec folders for each feature; test cases inside tasks |
| Matt Pocock, [Software Fundamentals Matter More Than Ever](https://ai.engineer/talks/v4F1gFy-hqg-software-fundamentals-for-ai-coding) | Shared glossary ("ubiquitous language"); small steps; deep modules |
| Patrick Debois (Tessl), [Context Is the New Code](https://ai.engineer/talks/bSG9wUYaHWU-context-is-new-code) | Treat agent instructions like code: lint, eval, version, observe |
| Sean Grove (OpenAI), [The New Code: Specifications as the Source of Truth](https://ai.engineer/talks/8rABwKRsec4-specifications-are-the-new-code) | Versioned Markdown specs; clause IDs with example tests |
| Alex Gavrilescu, [Backlog.md](https://ai.engineer/talks/zMXKhhwiCIc-backlog-md-terminal-kanban-board-managing-tasks) | Small Markdown tasks with acceptance criteria and plan; three review checkpoints |

---

## 2. Findings

### 2.1 Write down only what the code can't tell the agent

Anthropic's best practices say CLAUDE.md works best when it holds only:
- how to confirm work: the exact test, typecheck and lint commands, and how to run a single test file
- places where the code is misleading
- decisions that aren't in the repo
- anything you've had to correct twice

The same page lists "Describe your architecture and file layout in CLAUDE.md" as outdated advice, because "Claude reads the repo itself. Only write down what isn't in there." The memory docs recommend under 200 lines per file. Longer files use more context and agents follow them less reliably.

Dex Horthy is blunter. Of code, function names, comments and documentation, he says documentation holds the most "lies" in a codebase. Keeping it current "probably" won't happen, so he prefers "on-demand compressed context": a research document built from the code for each task.
[Research, Plan, Implement — 12:39](https://www.youtube.com/watch?v=rmvDxxNubIg&t=759)

### 2.2 Load detail only when it's needed

The context engineering article describes Claude Code as a hybrid. CLAUDE.md is loaded up front, and everything else is found "just in time" with glob and grep. Folder names and naming conventions are themselves signals. Its guiding principle is to find "the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome."

The Skill best practices add a practical rule: keep references one level deep. Claude may only partly read files that are linked from other linked files.

### 2.3 "Done" must be something the agent can run

Anthropic's checklist before an unattended run:
1. Does it know what done looks like?
2. Can it check its own work?
3. What may it touch?
4. What stops it?
5. Who signs off?

The best practices also ask for *evidence*: "'All tests pass' on its own tells you very little."

In the long-running harness, an initializer agent wrote 200+ features into a JSON list, all marked `passes: false`, and later sessions could only flip that flag. JSON was chosen because "the model is less likely to inappropriately change or overwrite JSON files compared to Markdown files."

Kiro puts explicit test cases in each task so that "done" means verified, not claimed.
[Spec-Driven Development — 17:37](https://www.youtube.com/watch?v=HY_JyxAZsiE&t=1057)

### 2.4 Write specs about the product, not the implementation

In the harness-design article, the planner agent stays at product level on purpose: "if the planner tried to specify granular technical details upfront and got something wrong, the errors in the spec would cascade into the downstream implementation." Before each sprint, the generator and evaluator agree a "sprint contract" (testable done criteria) to bridge user stories and code.

### 2.5 Keep a shared glossary

Matt Pocock keeps a "ubiquitous language" Markdown file of terms. In his experience it improves planning, makes the agent less wordy, and keeps implementation closer to the plan.
["Software Fundamentals Matter More Than Ever" — Matt Pocock — 8:57](https://www.youtube.com/watch?v=v4F1gFy-hqg&t=537)
His PRDs also name which modules and interfaces change.
["Software Fundamentals Matter More Than Ever" — Matt Pocock — 15:17](https://www.youtube.com/watch?v=v4F1gFy-hqg&t=917)

### 2.6 Leave handoff files for work that spans sessions

Each session in Anthropic's harness:
1. Run `pwd`.
2. Read the progress file and `git log`.
3. Read the feature list and pick the highest-priority unfinished feature.
4. Run `init.sh` and a smoke test.
5. Work on that one feature.
6. End with a commit and a progress note.

The article compares this to engineers "working in shifts" who arrive with no memory of the previous shift.

### 2.7 Put human review where it matters most

Horthy: "a bad part of a plan could be a hundred bad lines of code," and a misunderstanding in research sends everything that follows in the wrong direction.
[Research, Plan, Implement — 16:42](https://www.youtube.com/watch?v=rmvDxxNubIg&t=1002)

Backlog.md uses three checkpoints: acceptance criteria, then the plan, then the code.
[Backlog.md — 10:51](https://www.youtube.com/watch?v=zMXKhhwiCIc&t=651)

### 2.8 Rules that must never break go in hooks, not docs

Anthropic: CLAUDE.md lines are guidelines, and Claude may decide one doesn't apply. "If you keep adding emphasis to a CLAUDE.md line and Claude still misses it, that's a sign the line belongs in a hook."

### 2.9 Treat context like code

Debois says to lint, evaluate, version and observe agent instructions, and to treat PR feedback as feedback on the context.
[Context Is the New Code — 18:43](https://www.youtube.com/watch?v=bSG9wUYaHWU&t=1123)

Grove describes the Model Spec as versioned Markdown where every clause has an ID and example prompts that act as tests.
[The New Code: Specifications as the Source of Truth — 9:31](https://www.youtube.com/watch?v=8rABwKRsec4&t=571)

### 2.10 Scale ceremony to the task

Horthy: a button colour change needs only a prompt. A medium feature across repos needs research and then a plan. He also warns against tools that "spew out a bunch of Markdown files."

### The tension found

- **Kiro:** keep persistent spec folders for each feature.
- **Horthy:** persistent docs go stale, so research fresh for each task.

---

## 3. First proposal (Claude, before the debate)

A layered set of files:
- `CLAUDE.md`
- `.claude/rules/`
- `.claude/skills/`
- `docs/product/overview.md`
- `glossary.md`
- `features.json`
- `docs/architecture/modules.md`
- ADRs
- a `work/<ticket>/` folder per task, holding `spec.md`, `research.md`, `plan.md` and `progress.md`

---

## 4. Debate (Claude, OpenAI Sol, Gemini 4 Neon)

### Round 1: independent critiques

Both Sol and Gemini agreed with:
- a short root file
- executable checks over prose
- a glossary that maps domain terms to names in the code
- testable "done" criteria

**Both rejected:**
- `features.json` for brownfield repos. A checked-in `passes: true` drifts from reality, and the tests are the real record.
- Four files per task, which is too much ceremony.

**Sol added:**
- A runnable starting point: seed data, local auth, which tests need services.
- A precedence rule for when code, tests and contracts disagree, with a named person to escalate to.
- A verification record in the handoff.
- Documented compatibility obligations: old records, tenants, flag variants.
- Area rules that agents can find *before* editing.

**Gemini added:**
- Committing `research.md` and `plan.md` to main "poisons" later greps, because stale `file:line` claims get treated as fact.
- Name one "golden example" to copy, and mark legacy code as not to be imitated.
- `.claude/rules` and `.claude/skills` lock you to one tool, so use `<area>/AGENTS.md` files next to the code.
- A central `modules.md` and unpruned ADRs go stale and mislead.
- CI checks that docs are still fresh.

### Round 2: disputes settled

| Dispute | Outcome |
|---|---|
| Keep ADRs? | Yes, only for decisions whose reasoning prevents harmful changes. `status: active/superseded`, superseded ones linked to replacements, root points to an index of active ones |
| Where does area guidance go? | `<area>/AGENTS.md` is canonical and tool-neutral, listed in a table in the root `AGENTS.md`. `CLAUDE.md` is just `@AGENTS.md`. `.claude/rules` only as a Claude-specific guard on edits (path-triggered loading fires too late for investigation) |
| Task research or plans on main? | No. Keep them in the issue or PR, and promote lasting findings into contracts, ADRs or area docs before merge. Sol allows one exception: a migration plan coordinating several PRs, with an owner and a retirement condition. Gemini says never |
| Golden example and legacy quarantine? | Yes, in the root wherever agents face a repo-wide choice between patterns. Say whether legacy code may be extended, only fixed, or should be migrated |
| Precedence rule and verification record? | Both are must-haves. External/security contracts > contract tests > production behaviour > prose. Stop and escalate on migrations, auth and public API breaks |
| CI checks on docs? | Fail only on mechanical problems: dead links and commands that no longer run. Factual claims get reviewed alongside the code change |

### Consensus

> Commit only intent and contracts that will last. Let tests prove behaviour. Keep each task's working notes in its issue or PR.

### How the proposal changed

| First proposal | Final |
|---|---|
| `features.json` pass/fail list | Dropped for brownfield (tests are the record). Still fine for greenfield builds run across many sessions |
| `work/<ticket>/` with 4 files | Issue or PR body is the only task record; `.scratch/` gitignored for throwaway notes |
| `.claude/rules/` for area rules | `<area>/AGENTS.md`; `.claude/rules` only for Claude-specific edit guards |
| `docs/architecture/modules.md` | Removed in favour of area files next to the code |
| — | Added: golden example vs legacy, precedence plus escalation owner, verification record, local bootstrap, CI doc check |

---

## 5. Final structure (what this template ships)

```
AGENTS.md                  root (~150 lines): bootstrap, fast test, boundaries, patterns, precedence, index
CLAUDE.md                  @AGENTS.md
<area>/AGENTS.md           invariants, compatibility obligations, example to copy (from docs/_templates/)
docs/product.md            users, flows, non-goals, durable constraints, glossary
docs/decisions/            ADRs that prevent harmful changes, active/superseded index
docs/runbooks/             high-risk procedures that can't be automated
tests + lint + hooks + CI  what passes, and rules that must never break
Issue / PR body            acceptance criteria or repro, plan, verification record, findings promoted
```

---

## 6. Limitations

- AI Engineer MCP: searching across all transcripts wasn't available on 2026-12-05. Talks were found through metadata search, and their transcripts were then read one by one. Relevant talks may have been missed.
- Firecrawl's MCP connector wasn't authorised in the session, so the Firecrawl CLI was used instead.
- Debate participants were language models reasoning from their own experience as coding agents, not from measured outcomes. None of the recommendations was benchmarked.
- Anthropic's guidance assumes current models (1M-token context, automatic compaction). Some advice, such as how aggressively to manage context, may change as models change.
