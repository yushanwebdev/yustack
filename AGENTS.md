# AGENTS.md

This repo is a set of agent skills, not an application. The files under `skills/*/assets/` are
templates that a skill copies into someone else's project, so their `TODO`s and relative links are
intentional: leave them unresolved here.

## Commands

```sh verify
python3 -c "import ast; ast.parse(open('skills/build/assets/check-docs.py').read())"
python3 -c "import json,sys; [json.load(open(f)) for f in ('.claude-plugin/plugin.json', '.claude-plugin/marketplace.json')]"
```

## Rules

| Rule | Enforced by |
|---|---|
| Each skill folder works when copied alone: it links only to files inside itself | review |
| A new skill is listed in `.claude-plugin/plugin.json` and the README table | review |
| A doc a skill creates has exactly one owning skill | review |

## Gotchas

- Some installers copy one skill folder at a time, so a shared folder across skills would break them.
- `skills/build/assets/check-docs.py` skips `.claude`, `.agents`, `.codex`, `.cursor` and `.gemini`,
  because installed skill assets contain links that only resolve after copying.
