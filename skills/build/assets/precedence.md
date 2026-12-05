<!--
Paste into the root AGENTS.md as a section, below Gotchas. Adjust the list to the sources your repo has.
Delete this comment.
-->

## When sources disagree

Precedence, highest first:

1. External, security and compliance contracts (published API docs, active ADRs)
2. Contract and regression tests
3. Observed production behaviour (it may be intentional, so check before fixing a quirk)
4. Prose docs and comments

If a change would move behaviour against a higher source, stop and escalate to: `TODO: owner / team / channel`.
