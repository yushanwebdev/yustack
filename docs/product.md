# Product

<!--
The "why" an agent can't read from the code. Keep it about intent and constraints,
not implementation: implementation details here go stale and mislead.
Delete this comment and every TODO once filled in.
-->

## What it is

TODO: one paragraph. What the product does and the problem it solves.

## Users

| User | What they're trying to do |
|---|---|
| TODO | TODO |

## Core flows

The journeys that must keep working. Each should have an end-to-end test; link it.

| Flow | Steps (short) | Test |
|---|---|---|
| TODO: e.g. Sign up | TODO | `TODO: path/to/e2e/signup.spec.ts` |

## Non-goals

Things we deliberately don't do, so agents don't "helpfully" add them.

- TODO

## Durable constraints

Promises callers and customers rely on: compatibility, compliance, SLAs, data retention,
tenants or plans that behave differently, feature flags with long-lived variants.

- TODO

## Glossary

One name per concept, used the same way in conversation, tickets and code.
When the code name differs from the domain term, say so here.

| Term | Meaning | Name in code |
|---|---|---|
| TODO: e.g. Workspace | TODO: a billing and permission boundary that owns projects | `TODO: Org` (legacy name) |
