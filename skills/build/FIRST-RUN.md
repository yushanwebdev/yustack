# First run

Create the agent docs and the checks that keep them true. Write only what an agent cannot work out
from the code.

## 1. Explore

Read package manifests and their scripts, CI config, `.env.example`, the test layout, and any
`CLAUDE.md`, `GEMINI.md` or `.cursor/rules/`.

If the repo has no application code yet, scaffolding it is the first slice of this build: do that,
then return here.

Done when you can state the install, test, lint, typecheck and run commands, each one run in this
session and seen to finish.

## 2. Create `AGENTS.md`

Copy [assets/AGENTS.md](assets/AGENTS.md) to the repo root and fill it in:

- Command blocks: the commands from step 1. Keep the `sh bootstrap` and `sh verify` tags, because
  the check script finds the blocks by them.
- Rules: keep the rows that apply to this repo and delete the rest. Ask the user what else must
  always go to a human or must never be edited.
- Gotchas: only what you hit in step 1. Delete the placeholder if there is nothing.
- Read when: one line for each agent doc that already exists, such as `docs/product.md`.

If an existing `CLAUDE.md` or `GEMINI.md` has content, move what still holds into `AGENTS.md` and show
the user what you dropped.

Done when `grep -n "TODO" AGENTS.md` prints nothing.

## 3. Point every agent at the one file

- Claude Code: `CLAUDE.md` containing the single line `@AGENTS.md`.
- Gemini CLI: `.gemini/settings.json` containing `{"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}}`,
  merged into the file if it exists.
- Codex, Cursor and Antigravity read `AGENTS.md` without configuration.

Create only the files for agents the user says they use. Ask once if you cannot tell.

Add `.scratch/` to `.gitignore`.

## 4. Install the checks

- Copy [assets/check-docs.py](assets/check-docs.py) to `scripts/check-docs.py`.
- Copy [assets/docs-freshness.yml](assets/docs-freshness.yml) to `.github/workflows/docs-freshness.yml`
  and fill its two `TODO`s with the toolchain and services the command blocks need. For CI other than
  GitHub Actions, add the same two commands to the existing pipeline.

Done when `python3 scripts/check-docs.py check` prints 'Doc check passed' and
`python3 scripts/check-docs.py run` runs the real commands and exits 0.
