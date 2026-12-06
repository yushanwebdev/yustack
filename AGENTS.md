# AGENTS.md

This repo is a set of agent skills, not an application. The files under `skills/*/assets/` are
templates that a skill copies into someone else's project, so their `TODO`s and relative links are
intentional: leave them unresolved here.

## Commands

```sh verify
python3 -c "import ast; [ast.parse(open(f).read()) for f in ('skills/build/assets/check-docs.py', 'skills/pilot/assets/plan-site.py')]"
python3 -c "import json,sys; [json.load(open(f)) for f in ('.claude-plugin/plugin.json', '.claude-plugin/marketplace.json')]"
python3 -c "import json; m=[json.load(open(f)) for f in ('.claude-plugin/plugin.json', '.codex-plugin/plugin.json', '.antigravity-plugin/plugin.json')]; json.load(open('.agents/plugins/marketplace.json')); assert len({(x['name'], x['version']) for x in m}) == 1, 'plugin manifests disagree on name or version'"
```

## Rules

| Rule | Enforced by |
|---|---|
| Each skill folder works when copied alone: it links only to files inside itself | review |
| A new skill is listed in `.claude-plugin/plugin.json` and the README table | review |
| A doc a skill creates, and each section of a work file, has exactly one owning skill | review |
| The Claude Code, Codex and Antigravity manifests agree on name and version | the `sh verify` block |

## Gotchas

- Each agent has its own manifest: `.claude-plugin/`, `.codex-plugin/` plus `.agents/plugins/marketplace.json`,
  and `.antigravity-plugin/`. Antigravity's schema rejects unknown fields, so add only fields its docs list.
- `pilot` drives the other five skills by name, so it is the one skill that does not work when copied
  alone. Its override of their 'show the user' steps lives only in `skills/pilot/SKILL.md`.
- `skills/pilot/assets/plan-site.py` reads the Plan headings that `skills/deepen/SKILL.md` step 6 defines
  (`### Choices`, `#### C1: ...`, `- **Chosen**: ...`). Change the format in both or the page loses items.
- Some installers copy one skill folder at a time, so a shared folder across skills would break them.
- `skills/build/assets/check-docs.py` skips `.claude`, `.agents`, `.codex`, `.cursor` and `.gemini`,
  because installed skill assets contain links that only resolve after copying.
