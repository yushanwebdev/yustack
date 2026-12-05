# Pilot routing

Which model does which job when the pilot skill runs. Edit this file to change the routing;
the pilot reads it at the start of every run.

| Role | Provider and model | Used for |
|---|---|---|
| Orchestrator | TODO: the strongest reasoning model available | Outcome, design choices, gates, reading results |
| Scout | TODO: a fast, cheap model | Reading the codebase, running checks, mechanical edits, doc updates |
| Builder | TODO: a strong coding model | Writing the checks and the code |
| Reviewer | TODO: the strongest model from a different vendor than the builder | Reviewing the diff in a fresh context |

## Limits

- Review rounds on one finding before it becomes a question for the user: 3
- Attempts at a failing check before it becomes a question for the user: 3
- Builders running at once: 2
