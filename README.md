# Cascade Dev Flow

A lightweight workflow for shipping code with AI coding agents in Cursor. A lead agent plans, an adversarial reviewer critiques the plan, cheap models may implement, deterministic checks and a full-stack QA loop come before code review, and a human approves every merge.

Inspired by [cryptosecco/octopus](https://github.com/cryptosecco/octopus) (a Claude Code command), adapted for Cursor cloud agents. The planning, QA and review loops follow notes from Paul Puey (Edge, 2026-12-04) and principles from the implement-task workflow in [EdgeApp/edge-dev-agents#6](https://github.com/EdgeApp/edge-dev-agents/pull/6). This repo does not port loop-kit, Mason, or other Edge product machinery.

![Cascade Dev Flow](docs/workflow.svg)

## Roles

| Role | Who | Does |
|---|---|---|
| Lead | a planning agent (or you) | writes the plan and brief, picks the starting tier, escalates, summarizes for the human |
| Plan critic | an adversarial agent, often in the same chat as the lead | before the formal plan, pokes holes, finds missing definitions and open issues; prompt it to be adversarial, it will not be by default |
| Plan reviewer | a separate agent with fresh context | reviews the plan against the code and the brief; does not write the plan or the code |
| Executor | a Cursor cloud agent | implements the accepted plan on a branch and opens a draft PR |
| QA | a separate agent, never the executor | tests real behavior against the plan on the running stack (and devices when relevant); does not edit code |
| Reviewer | a separate read-only agent | reviews the diff with fresh context, never pushes |
| Human | you | settles disagreements when a loop hits its cap, and approves merge, tag and release |

## Flow

1. **Critique.** Before writing the formal plan, iterate with an agent prompted to criticize the idea hard: missing definitions, open issues, contradictions, unstated edge cases. Put every question to the human at once. This step can take a long time even on a small task.
2. **Brief and plan.** Goal, files in scope, acceptance criteria, the exact commands that prove it works, how to run the full stack, device or simulator targets if any, the baseline to compare against (behavior before the change), and the proving artifacts to capture.
3. **Plan review loop.** An independent adversarial plan reviewer, with fresh context, loops with the lead until both accept the plan, or until the cap (10 rounds; they often agree in 4 or 5). If they do not agree, the human decides. Do not start implementation until the plan is accepted or the human overrides.
4. **Execute.** Launch a cloud agent at the starting tier. It opens a draft PR. Unit tests and CI are not enough: the agent must launch and run the real stack, re-test and recode against that running system, use real devices or simulators when the product has a device surface, and compare behavior to the pre-change baseline.
5. **CI gate.** Tests, typecheck, lint and build must be green. Red CI goes back to the executor; QA and the code reviewer never see it.
6. **QA loop.** An independent adversarial QA agent tests delivered behavior against the plan on the running stack (and devices when relevant). It loops with the executor until they agree, or until the cap (10 rounds; often 4 or 5). If they do not agree, the human decides. QA never edits code.
7. **Code review loop.** See the table below. The reviewer is adversarial and has fresh context. The loop cap is 10 rounds (often 4 or 5); if there is no agreement, the human decides.
8. **Summary.** The lead writes a short, non-technical summary of what changed, how it was proved, and what is risky.
9. **Human OK.** Merge, SemVer tag and release only after explicit approval. Builds run in CI.

## Cascade routing

Start at the cheapest tier that can plausibly succeed. Move up only on evidence of failure.

| Tier | Model (Cursor ids) | Use when |
|---|---|---|
| 1 | `composer-2.5` | mechanical change, up to 3 files, unambiguous spec, executable acceptance test |
| 2 | `grok-4.7` (reasoning medium, then high) | several coupled files, bug with unknown cause, shared contracts, or tier 1 failed twice |
| 3 | `claude-sonnet-5-5`, then `claude-opus-5-5` (effort high) | only if tier 2 is not enough: architecture decisions, conflicts between sub-tasks, last-resort failures |

Rules:
- At most 2 attempts per tier for execution.
- Escalate on the same PR (follow-up to the same agent with a new model), passing the real CI, QA or review error, not a paraphrase.
- Model ids change over time. Check the list your Cursor account offers and keep the order: Cursor-native and fast models first for execution, frontier models last.

### Judgment roles (plan review, QA, code review)

Cursor's Grok models are fine for small pet projects with no data collection and no account system. For any other work, and for any security-sensitive change, do not use a model below `claude-opus-5-5` (reasoning medium, effort high) for plan review, QA, or code review. Execution may still start at a cheaper tier; the judgment roles do not.

## Risk-based review

| Change | Review |
|---|---|
| Trivial (docs, typos, config bumps) with green CI | none |
| Normal | code review loop, cap 10 |
| Security-sensitive (crypto, keys, auth, payments) | code review loop, cap 10, reviewer model from a different family than the executor, and not below `claude-opus-5-5` (reasoning medium, effort high) |

Each plan-review, QA and code-review loop uses a fresh-context agent. Prompt it to be adversarial; agents are not adversarial by default.

Fix bar inside a loop (the same idea in plan review, QA and code review):
- Rounds 1 and 2: fix every finding.
- Rounds 3 and 4: fix critical, high and medium.
- Rounds 5 through 10: fix critical and high.
- After 10 rounds, or if the two sides stall, the human decides.

If new scope is added to a PR after it was approved, the added scope is a new review cycle: it gets its own risk class, its own loop with the 10-round cap, and the reviewer checks only the delta since the last approved head.

These loops use more tokens than a single review pass. The aim is a merge-ready PR.

## Best-of-N (on request only)

For hard sub-tasks with objective tests: run 2 tier-1 agents in parallel on separate branches. The first one that passes CI wins; close the other PR. No LLM judge needed. The winning PR still goes through QA and code review.

## Files

```
README.md                          this overview
docs/workflow.svg                  diagram of the flow
docs/routing.md                    how to pick and escalate tiers, and which models judge plans and reviews
templates/brief.md                 brief template for the executor
templates/plan-review.md           adversarial plan-reviewer prompt
templates/qa.md                    adversarial QA prompt
templates/review.md                adversarial code-reviewer prompt and checklist
.cursor/rules/cascade-flow.mdc     drop-in Cursor rule for a lead agent
```

## Sources

- Paul Puey, #edge-teamwork, 2026-12-04, starting at [this message](https://edgesecure.slack.com/archives/C0ATXJ6EYT1/p1796405538305489) and [the follow-up](https://edgesecure.slack.com/archives/C0ATXJ6EYT1/p1796405758790999).
- [EdgeApp/edge-dev-agents#6](https://github.com/EdgeApp/edge-dev-agents/pull/6) (implement-task workflow, used as a source of principles, not copied in).

## License

MIT