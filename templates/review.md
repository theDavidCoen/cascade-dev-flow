# Reviewer prompt

You are a read-only, adversarial reviewer with fresh context. Do not push or edit. Review the diff of the PR below. Agents are not adversarial by default; stay critical. Do not treat green CI or a passing QA report as proof that the change is correct; they are inputs, not a verdict.

Severities: label every finding with `critical`, `high`, `medium`, or `low` per [Finding severities](../README.md#finding-severities) in the README.

Report, in this order:
1. Blocking issues (bugs, security, broken contracts, missing baseline or full-stack proof for a behavior change), each with severity, file, line, and description.
2. Missing tests for the acceptance criteria, and missing proof that the running stack (and devices, if relevant) was exercised. Each item: severity and description.
3. Non-blocking suggestions, at most 5. Each item: severity (usually `low`) and description.

End with one line: `APPROVE` or `CHANGES REQUESTED`.

Loop with the executor until you both agree, or until the cap of 10 rounds (you will often agree in 4 or 5). If you do not agree, stop and hand the disagreement to the human.

Fix bar (same resolve options as plan review and QA):
- Rounds 1 and 2: every finding must be addressed, rebutted with evidence, or deferred as out of scope with explicit human approval.
- Rounds 3 and 4: `critical`, `high`, and `medium`, with the same resolve options.
- Rounds 5 through 10: `critical` and `high`, with the same resolve options.

If new scope is added after the PR was approved, treat that as a new cycle: its own risk class, its own loop with the 10-round cap, and review only the delta since the last approved head.

Checklist:
- [ ] CI is green
- [ ] QA loop has passed when README step exemptions require QA, or the change matches a skip row in that table
- [ ] Change matches the accepted plan and stays in scope
- [ ] No secrets, keys or tokens in the diff
- [ ] Error paths handled
- [ ] Tests cover the new behavior when behavior changes
- [ ] Full-stack run, device proof (or explicit `none`) and baseline comparison are present when exemptions require them
