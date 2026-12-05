# AGENTS.md

## Commands

CI runs the `sh bootstrap` block, then the `sh verify` block. Only put commands that finish in them.

```sh bootstrap
# TODO: commands you have run and seen finish, e.g.
# pnpm install
# cp .env.example .env
```

- One test file (fast loop): `TODO: e.g. pnpm vitest run path/to/file.test.ts`
- Run the app: `TODO: e.g. pnpm dev` → `TODO: http://localhost:3000`

```sh verify
# TODO: commands you have run and seen finish, e.g.
# pnpm tsc --noEmit
# pnpm lint
# pnpm test
```

## Rules

A rule with nothing enforcing it is a guideline. When the same mistake happens twice, add the rule
here and enforce it at the highest level that works (design, types, lint, test, prose last).
Delete a row once the mistake is impossible.

| Rule | Enforced by |
|---|---|
| Every env var the code reads is in `.env.example` with a comment | `scripts/check-docs.py check` |
| Documented commands still run | `scripts/check-docs.py run` |
| `.scratch/` is never committed | `scripts/check-docs.py check` |
| Ask a human before writing a database migration | human review |
| Ask a human before changing authentication, authorisation or permissions | human review |
| Ask a human before breaking a public API, event schema or other external contract | human review |
| Ask a human before anything irreversible: sending email, charging money, deleting data, deploying | human review |

## Gotchas

- `TODO: only what cost time and the code does not show, e.g. src/legacy/ looks unused but is still live`

## Read when

- `TODO: one line per doc that exists, worded by when to read it, e.g. Before naming a new concept: glossary in docs/product.md`

Each piece of work has one file in `docs/work/`. Only files with `status: open` or `building` describe
current work; a shipped one is history, so check its file paths against the code before relying on them.
Throwaway notes go in `.scratch/`.
If your change makes a line in these docs untrue, fix or delete that line in the same PR, and report the commands you ran and their output.
