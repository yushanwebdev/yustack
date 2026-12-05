# AGENTS.md

<!--
Root instructions for coding agents (Claude Code, Codex, Gemini, Cursor, ...).
Loaded into every session, so every line costs attention on every task.

Rules for this file:
- Keep it under ~150 lines. Only write what an agent can't work out from the code.
- Don't describe the file tree or architecture; agents read the repo themselves.
- A rule that must never be broken belongs in a hook, lint rule or CI check, not here.
- If you've corrected an agent twice for the same thing, add a line.
Delete this comment and every TODO once filled in.
-->

## Bootstrap

<!-- TODO: the shortest path from a fresh clone to a running app with real data. -->

- Install: `TODO: e.g. pnpm install`
- Env: `TODO: e.g. cp .env.example .env` (see `.env.example` for what each var does)
- Seed / fixtures: `TODO: e.g. pnpm db:reset && pnpm db:seed`
- Local auth: `TODO: e.g. log in as seed user dev@example.com / password, or set AUTH_BYPASS=1`
- External services: `TODO: what is mocked locally and how (e.g. MSW handlers in test/mocks/)`
- Run: `TODO: e.g. pnpm dev` → `TODO: http://localhost:3000`

## Verify your work

- One test file (fast loop): `TODO: e.g. pnpm vitest run path/to/file.test.ts`
- Typecheck: `TODO`
- Lint: `TODO`
- Full suite before handing off: `TODO`
- Tests needing services or credentials: `TODO: list them, so a setup failure isn't mistaken for a regression`

Always report evidence: the commands you ran and their output. Record anything you could not verify.

## Patterns: copy this, not that

<!-- TODO: brownfield repos have several eras of code. Name ONE file to copy per common change. -->

| Change | Copy this | Don't imitate (legacy) | Legacy status |
|---|---|---|---|
| New API endpoint | `TODO: path/to/good/example` | `TODO: path/to/legacy/` | `TODO: extend only / fix only / migrate` |
| New UI screen | `TODO` | `TODO` | `TODO` |

## Boundaries

Stop and ask a human before:

- Writing or changing a database migration
- Changing authentication, authorization or permissions
- Breaking a public API, event schema or other external contract
- `TODO: anything irreversible: sending email, charging money, deleting data, deploying`

Never edit: `TODO: e.g. generated/, vendor/, *.lock by hand`

## When sources disagree

Precedence, highest first:

1. External, security and compliance contracts (published API docs, `docs/decisions/` marked active)
2. Contract and regression tests
3. Observed production behaviour (it may be intentional, so don't "fix" a quirk without checking)
4. Prose docs and comments

If a change would move behaviour against a higher source, stop and escalate to: `TODO: owner / team / channel`.

## Gotchas

<!-- TODO: places where the code is misleading. Examples: -->

- `TODO: e.g. src/legacy/ looks unused but is still live for v1 tenants`
- `TODO: e.g. integration tests need DATABASE_URL, see .env.example`

## Where to look next

- Product intent, users, non-goals, glossary (domain term → code name): [docs/product.md](docs/product.md)
- Active decisions and why they were made: [docs/decisions/README.md](docs/decisions/README.md)
- High-risk procedures (release, migrations, incident): [docs/runbooks/README.md](docs/runbooks/README.md)
- Area guidance lives next to the code in `<area>/AGENTS.md`:

<!-- TODO: list every area file so agents find it while investigating, not only once they start editing. -->

| Area | Guidance |
|---|---|
| `TODO: src/billing/` | `TODO: src/billing/AGENTS.md` |

## How to work a task

The issue or PR body is the only task record. Don't commit research notes or plans to the repo.

1. Read the issue: acceptance criteria (feature) or repro and expected vs actual (bug).
2. Research the relevant code fresh. Scale this to the task: a one-line fix needs none.
3. Bug: write a failing test that reproduces it before fixing.
4. Put the plan in the PR description for anything beyond a small change.
5. Implement in small steps, running the fast test as you go.
6. Fill in the PR verification record: commands, results, anything unverified.
7. Promote lasting findings before merge: new invariant → area `AGENTS.md`, new term → glossary,
   new load-bearing decision → ADR. Don't promote anything a test can enforce instead; write the test.
