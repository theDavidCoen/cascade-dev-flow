# Routing and escalation

## Picking the starting tier (execution)

Ask four questions about the sub-task:

1. Does it touch more than 3 files?
2. Is the spec ambiguous or the cause of a bug unknown?
3. Does it change a contract other code depends on (API, schema, shared types)?
4. Is it security-sensitive?

- All "no": tier 1 (`composer-2.5`).
- Any of 1-3 "yes": tier 2 (`grok-4.7`).
- An architecture decision, or tiers 1 and 2 already failed: tier 3.
- Question 4 does not raise the execution tier by itself; it raises the review level and locks the judgment roles to `claude-opus-5-5` (reasoning medium, effort high).

## Judgment roles

Plan review, QA and code review are judgment roles. They are not part of the cheap-first execution cascade.

- Small pet project with no data collection and no account system: a cheaper model is acceptable for these roles.
- Any other work, and any security-sensitive change: do not go below `claude-opus-5-5` (reasoning medium, effort high). Do not use Cursor Grok or Composer for these roles in that case.
- Prompt every judgment agent to be adversarial. Agents try to be agreeable by default.

## Escalating (execution)

| Attempt | Model |
|---|---|
| 1 | starting tier |
| 2 | same tier, with the real error from attempt 1 |
| 3 | next tier, with both errors |

Pass the failing CI log excerpt, the QA findings or the reviewer's findings verbatim. Keep the same branch and PR so history and context are preserved.

## Loop caps (plan review, QA, code review)

Each loop is a fresh-context agent against the lead or executor, cap 10 rounds (they often agree in 4 or 5). If they do not agree, or the cap is hit, the human decides.

Fix bar:
- Rounds 1 and 2: every finding.
- Rounds 3 and 4: critical, high and medium.
- Rounds 5 through 10: critical and high.

## Examples

- Rename a config key in 2 files, test exists: tier 1 execution. Still write a short plan, run plan review, and compare to a baseline if behavior can change.
- Flaky test, cause unknown: tier 2 execution.
- Split a module into a new package boundary: tier 3 execution, Opus for plan review and code review.
- Change to signing code, 1 file: tier 1 execution, Opus for plan review, QA and code review, reviewer from a different model family than the executor, full-stack or device proof plus a pre-change baseline.
- Side project with no accounts and no data collection: the execution cascade and cheaper judgment models are fine; the loops still apply when the change is more than trivial docs.