# Routing and escalation

See [Step exemptions](../README.md#step-exemptions) and [Finding severities](../README.md#finding-severities) in the README. Those sections are normative.

## Picking the starting tier (execution)

Ask four questions about the sub-task:

1. Does it touch more than 3 files?
2. Is the spec ambiguous or the cause of a bug unknown?
3. Does it change a contract other code depends on (API, schema, shared types)?
4. Is it security-sensitive?

- All "no": tier 1 (`composer-2.5`).
- Any of 1-3 "yes": tier 2 (`grok-4.7`).
- An architecture decision, or tiers 1 and 2 already failed: tier 3.
- Question 4 does not raise the execution tier by itself; it raises the review level and locks judgment roles to the floor in the README.

## Judgment roles

Plan critic, plan review, QA and code review are judgment roles. They are not part of the cheap-first execution cascade.

- **No data collection and no account system:** a cheaper model is acceptable for these roles (including the plan critic).
- **Any other work**, and **any security-sensitive change:** do not go below `claude-opus-5-5` (reasoning medium, effort high). Do not use Cursor Grok or Composer for those roles in that case. The plan critic uses the same floor.
- If `claude-opus-5-5` is missing, renamed, or rate-limited, stop and ask the human to name the current best frontier model. Do not silently downgrade.
- **Security-sensitive code review:** prefer a reviewer from a different model family than the executor, at the Opus floor.
- **Anthropic executor fallback:** when tier 3 (Anthropic) executed the change, use fresh-context `claude-opus-5-5` with no shared history with the executor for each judgment role, and require human co-review before merge (see README).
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

Fix bar matches [Finding severities](../README.md#finding-severities) in the README (severities required on every finding):
- Rounds 1 and 2: every finding must be addressed, rebutted with evidence, or deferred as out of scope with explicit human approval.
- Rounds 3 and 4: `critical`, `high`, and `medium`, with the same resolve options.
- Rounds 5 through 10: `critical` and `high`, with the same resolve options.

## Examples

- Rename a config key in 2 files, test exists: tier 1 execution. If behavior can change, use the "any behavior change" row in the exemptions table; otherwise docs or version bump rules apply.
- Flaky test, cause unknown: tier 2 execution.
- Split a module into a new package boundary: tier 3 execution; Opus floor for plan critic (if used), plan review, QA, and code review; Anthropic fallback if the executor is tier 3.
- Change to signing code, 1 file: tier 1 execution; Opus for plan review, QA and code review; reviewer from a different model family than the executor when not Anthropic; full-stack or device proof plus a pre-change baseline.
- Product with no data collection and no account system: cheaper judgment models are allowed; loops still apply per the exemptions table when the change is not typo-only docs or a docs/version bump.
