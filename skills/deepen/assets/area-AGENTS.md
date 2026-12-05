# AGENTS.md: TODO area name

<!--
Copy to <area>/AGENTS.md next to the code it describes, and add a line under `## Read when`
in the root AGENTS.md ('Before changing <area>/: <area>/AGENTS.md') so agents find it while investigating.
Only what the code doesn't show. Keep it short; delete this comment.
-->

## Purpose

TODO: one or two lines. What this area owns, and what it deliberately doesn't.

## Invariants

Things that must stay true. Link the test that enforces each one where it exists.

- TODO: e.g. every charge is idempotent on `payment_intent_id` (`tests/billing/idempotency.test.ts`)

## Compatibility obligations

Behaviour that varies and must keep working: old records, tenants on other rollout paths,
long-lived feature-flag variants, external consumers of this area's API or events.

- TODO

## Copy this

- New TODO: `TODO: path/to/canonical/example`
- Legacy to avoid imitating: `TODO: path/` (extend only / fix only / migrate)

## Verify

- `TODO: fastest command that tests this area`
