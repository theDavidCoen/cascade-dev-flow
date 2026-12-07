# Cascade Dev Flow

A lightweight workflow for shipping code with AI coding agents in Cursor. A lead agent plans, an adversarial reviewer critiques the plan, cheap models may implement, deterministic checks and a full-stack QA loop come before code review, and a human approves every merge.

Inspired by [cryptosecco/octopus](https://github.com/cryptosecco/octopus) (a Claude Code command), adapted for Cursor cloud agents. Background for maintainers (not required to follow the flow): Paul Puey's 2026-12-04 #edge-teamwork Slack notes and principles from [EdgeApp/edge-dev-agents#6](https://github.com/EdgeApp/edge-dev-agents/pull/6). Those links may be private; every normative rule in this repo is self-contained below. This repo does not port loop-kit, Mason, or other Edge product machinery.

![Cascade Dev Flow](docs/workflow.svg)

## Roles

| Role | Who | Does |
|---|---|---|
| Lead | a planning agent (or you) | writes the plan and brief, picks the starting tier, escalates, summarizes for the human |
| Plan critic | an adversarial agent, often in the same chat as the lead | before the formal plan, pokes holes, finds missing definitions and open issues; prompt it to be adversarial, it will not be by default; subject to the judgment floor in [Judgment roles](#judgment-roles) |
| Plan reviewer | a separate agent with fresh context | reviews the plan against the code and the brief; does not write the plan or the code |
| Executor | a Cursor cloud agent | implements the accepted plan on a branch and opens a draft PR |
| QA | a separate agent, never the executor | tests real behavior against the plan on the running stack (and devices when relevant); does not edit code |
| Reviewer | a separate read-only agent | reviews the diff with fresh context, never pushes |
| Human | you | settles disagreements when a loop hits its cap, co-reviews when required, and approves merge, tag and release |

## Flow

1. **Critique.** Before writing the formal plan, iterate with an agent prompted to criticize the idea hard: missing definitions, open issues, contradictions, unstated edge cases. Put every question to the human at once. This step can take a long time even on a small task. Use the judgment floor for the plan critic unless an exemption in [Step exemptions](#step-exemptions) applies.
2. **Brief and plan.** Goal, files in scope, acceptance criteria, the exact commands that prove it works, how to run the full stack, device or simulator targets if any, the baseline to compare against (behavior before the change), and the proving artifacts to capture.
3. **Plan review loop.** Unless [Step exemptions](#step-exemptions) skips it: an independent adversarial plan reviewer, with fresh context, loops with the lead until both accept the plan, or until the cap (10 rounds; they often agree in 4 or 5). If they do not agree, the human decides. Do not start implementation until the plan is accepted or the human overrides.
4. **Execute.** Launch a cloud agent at the starting tier. It opens a draft PR. Unless an exemption applies, unit tests and CI are not enough: the agent must launch and run the real stack, re-test and recode against that running system, use real devices or simulators when the product has a device surface, and compare behavior to the pre-change baseline.
5. **CI gate.** Tests, typecheck, lint and build must be green. Red CI goes back to the executor; QA and the code reviewer never see it.
6. **QA loop.** Unless exemptions skip it: an independent adversarial QA agent tests delivered behavior against the plan on the running stack (and devices when relevant). It loops with the executor until they agree, or until the cap (10 rounds; often 4 or 5). If they do not agree, the human decides. QA never edits code.
7. **Code review loop.** Unless exemptions skip it: see [Risk-based review](#risk-based-review). The reviewer is adversarial and has fresh context. The loop cap is 10 rounds (often 4 or 5); if there is no agreement, the human decides.
8. **Summary.** The lead writes a short, non-technical summary of what changed, how it was proved, and what is risky.
9. **Human OK.** Merge, SemVer tag and release only after explicit approval. When [Anthropic executor fallback](#anthropic-executor-fallback) applies, human co-review is mandatory before merge. Builds run in CI.

## Step exemptions

Use this table as the only source for skipping critique, plan review, QA, code review, or full-stack and baseline work. Other docs point here.

| Class | Qualifies when | Plan critic / plan review | QA loop | Code review loop | Full stack and baseline |
|---|---|---|---|---|---|
| Typo-only docs | Spelling, grammar, or formatting in docs only; no config semantics and no behavior change | Optional | Skip | Skip | Skip |
| Docs or version/config bump | README, comments, templates in this repo, or dependency or config version bumps with no runtime behavior change | Brief only; plan review optional if acceptance is CI-only | Skip | Skip | Skip |
| Any behavior change | Anything that could change runtime output, APIs, UX, security, persistence, or data | Required (judgment floor) | Required | Per [Risk-based review](#risk-based-review) | Required |

Best-of-N winning PRs still follow this table: behavior-changing work does not skip QA or review.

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

### Judgment roles

The plan critic and every judgment role after it are subject to this section unless [Step exemptions](#step-exemptions) skips that role.

**Cheaper models allowed** only when the product has **no data collection and no account system**. Cursor Grok or Composer may run the plan critic and other judgment roles in that case.

**Otherwise**, and for **any security-sensitive change**, do not use a model below `claude-opus-5-5` (reasoning medium, effort high) for the plan critic, plan review, QA, or code review. Execution may still start at a cheaper tier; judgment roles do not.

If `claude-opus-5-5` is missing, renamed, or rate-limited in your Cursor account, **stop and ask the human**, who names the current best frontier model for judgment. Do not silently downgrade.

#### Different model family (security-sensitive code review)

The code reviewer should use a different model family than the executor when possible, at the Opus floor above.

#### Anthropic executor fallback

Tier 3 execution uses the Anthropic family. The Opus floor then cannot satisfy "different family" for judgment. When the executor is in the Anthropic family, every judgment role (plan critic if still required, plan review, QA, code review) must use a **fresh-context** `claude-opus-5-5` session with **no shared history** with the executor, and **human co-review is mandatory before merge** (in addition to the usual human OK).

## Finding severities

Every finding in plan review, QA, and code review must label one severity: `critical`, `high`, `medium`, or `low`.

| Severity | Meaning |
|---|---|
| `critical` | Unacceptable to ship: data loss, active security exposure, broken auth or payments, or total loss of a core user path with no workaround |
| `high` | Serious defect or regression: major feature broken, contract violated, or blocking issue for the stated acceptance criteria |
| `medium` | Incorrect or incomplete behavior with a reasonable workaround, or an important edge case missing |
| `low` | Polish, clarity, minor inconsistency, or a suggestion that does not block shipping |

Templates link here; use the same labels and fix bar below.

## Risk-based review

Applies when [Step exemptions](#step-exemptions) does not skip code review.

| Change | Review |
|---|---|
| Typo-only docs or docs/version/config bump (no behavior change) with green CI | none (see exemptions table) |
| Normal | code review loop, cap 10; reviewer at judgment floor; different family than executor when practical |
| Security-sensitive (crypto, keys, auth, payments) | code review loop, cap 10; judgment floor; reviewer from a different model family than the executor when the executor is not Anthropic; when the executor is Anthropic, use [Anthropic executor fallback](#anthropic-executor-fallback) |

Each plan-review, QA and code-review loop uses a fresh-context agent. Prompt it to be adversarial; agents are not adversarial by default.

**Fix bar** (plan review, QA, code review; every finding needs a severity):
- Rounds 1 and 2: every finding must be addressed, rebutted with evidence, or deferred as out of scope with explicit human approval.
- Rounds 3 and 4: `critical`, `high`, and `medium` findings only, with the same resolve options.
- Rounds 5 through 10: `critical` and `high` only, with the same resolve options.
- After 10 rounds, or if the two sides stall, the human decides.

If new scope is added to a PR after it was approved, the added scope is a new review cycle: it gets its own risk class, its own loop with the 10-round cap, and the reviewer checks only the delta since the last approved head.

These loops use more tokens than a single review pass. The aim is a merge-ready PR.

## Best-of-N (on request only)

For hard sub-tasks with objective tests: run 2 tier-1 agents in parallel on separate branches. The first one that passes CI wins; close the other PR. No LLM judge needed. The winning PR still follows [Step exemptions](#step-exemptions) and judgment rules for any behavior change.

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

## Sources (optional background)

Normative rules live in this README and linked docs only. The items below are historical pointers; Slack and some GitHub links may be private.

- Paul Puey, #edge-teamwork, 2026-12-04: [message 1](https://edgesecure.slack.com/archives/C0ATXJ6EYT1/p1796405538305489), [message 2](https://edgesecure.slack.com/archives/C0ATXJ6EYT1/p1796405758790999), [message 3](https://edgesecure.slack.com/archives/C0ATXJ6EYT1/p1796405873833209).
- [EdgeApp/edge-dev-agents#6](https://github.com/EdgeApp/edge-dev-agents/pull/6) (implement-task workflow; principles only, not copied in).

## License

MIT
