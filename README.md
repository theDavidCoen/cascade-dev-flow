# Cascade Dev Flow

A lightweight workflow for shipping code with AI coding agents in Cursor. A lead agent plans, one critic questions the idea, an executor implements (first-party models in Cursor cloud on the classic path, or a local open-weight model on [Hybrid](#hybrid-variant-experimental)), CI and QA run before code review, and a human approves every merge, tag, and release.

This README is the only normative source. [docs/routing.md](docs/routing.md) points here. [templates/](templates/) are the forms. [docs/workflow.svg](docs/workflow.svg) is a picture of this file. [.cursor/rules/cascade-flow.mdc](.cursor/rules/cascade-flow.mdc) points here. If another file in this repo disagrees with this README, this README wins.

Inspired by [cryptosecco/octopus](https://github.com/cryptosecco/octopus). Background for maintainers, not part of the flow: Paul Puey's 2026-12-04 #edge-teamwork Slack notes and principles from [EdgeApp/edge-dev-agents#6](https://github.com/EdgeApp/edge-dev-agents/pull/6). Those links may be private. This repo does not port loop-kit, Mason, or other Edge product machinery.

![Cascade Dev Flow](docs/workflow.svg)

## Roles

| Role | Who | Does |
|---|---|---|
| Lead | a planning agent, or you | writes the brief and the plan, launches every other agent, runs the loops, writes the summary |
| Plan critic | one judgment agent, on the [judgment model](#default-model) | returns one list of holes and questions. It is not the lead's chat |
| Plan reviewer | one judgment agent | reviews the plan against the code and the brief. Does not write the plan or the code |
| Executor | classic: a Cursor cloud agent; Hybrid: a coding agent on a local open-weight model on the human's machine | implements the accepted plan on a branch and opens a draft PR. When the local agent cannot push or open the draft PR, the [lead](#roles) does |
| QA | one judgment agent, never the executor | tests behavior against the plan. Posts one PR comment per round. Never edits, commits, or pushes |
| Reviewer | one judgment agent | reviews the diff. Posts one PR comment per round. Never edits, commits, or pushes |
| Human | you | confirms the brief, answers the critic, decides when a loop stalls or hits its cap, co-reviews when [Independence](#independence) requires it, and merges, tags, and releases |

QA and the reviewer post the report where the next agent will see it: a PR comment. They then stop. The lead launches the next agent. A report that exists only in a chat does not count.

Plan review runs before a PR may exist. The plan reviewer posts on the PR when one is open. Otherwise the lead commits the report on the branch next to the plan.

The human merges, tags, and releases. Agents do not run those git operations, including after the human has approved. The lead's summary links the green CI run, the QA `PASS` comment, the review `APPROVE` comment, and the proving artifacts. The summary is not the approval surface.

## Flow

Before step 1, the lead asks the human which variant to run: classic (this section) or [Hybrid](#hybrid-variant-experimental). Classic is the default question.

1. **Critique.** Before the plan critic is launched, the human confirms exemption, risk, data collection, account system, and Flow (`flow: classic` or `flow: hybrid`) in the brief. Exemption, risk, data collection, and account system pick the judgment model; Flow picks the executor path (classic cloud agent vs local Hybrid). Naming the variant in the request skips the lead's question only; the human must still write `flow: classic` or `flow: hybrid` in the brief before step 4. Until then, execution does not start. Skip the critic only when that confirmed exemption says so. Otherwise the plan critic is one judgment agent, on that model, with no shared history with the lead. It returns one list of holes and questions. The lead asks the human that list once, records the answers in the brief, and writes the plan. Further holes are plan-review findings. There is no second critic pass unless the human asks for one.
2. **Brief and plan.** Finish [templates/brief.md](templates/brief.md): acceptance, stack, devices, baseline, and the rest. Exemption, risk, data collection, account system, and Flow were confirmed in step 1. The accepted plan is pasted in the brief or committed on the branch before execution. A private chat link does not count. Do not start implementation until the plan is accepted, or the brief contains a human override. [Hybrid](#hybrid-variant-experimental) runs only after the human writes `flow: hybrid`.
3. **Plan review.** Unless the confirmed exemption skips it. The lead runs the loop in [Loops](#loops). The plan reviewer writes one report and stops.
4. **Execute.** Classic: launch at the [starting attempt](#starting-attempt) on a Cursor cloud agent. Hybrid: after the human has written `flow: hybrid`, [load and benchmark](#local-runtime) at this step, then launch H1; the four questions in [Starting attempt](#starting-attempt) pick only the classic row used after H3 fails or on a classic run. The executor opens a draft PR. Unless the confirmed exemption skips them, unit tests and CI are not enough: launch the real stack, re-test against that running system, and compare to the pre-change baseline. When the brief sets device proof to `human`, the human runs the named commands and attaches the artifacts. The executor does not claim it ran a device or a simulator that the executor which actually ran cannot run (for example a simulator only reachable on the human's machine while Hybrid runs locally). QA fails the PR when those artifacts are missing.
5. **CI gate.** CI is the commands in the brief. Tests, typecheck, lint, and build must be green when the brief lists them. A missing lint or typecheck script is green only when the brief lists that command as `absent`. Do not invent an extra job. Red CI returns to the executor as an [execution attempt](#what-counts-as-an-attempt). QA and the reviewer never see a red build.
6. **QA.** Unless the confirmed exemption skips it. The lead runs the loop. QA uses the same model as code review. QA posts one report and stops. QA never edits, commits, or pushes.
7. **Code review.** Unless the confirmed exemption skips it. See [Risk-based review](#risk-based-review). The reviewer posts one report and stops. The reviewer never edits, commits, or pushes.
8. **Summary.** The lead writes a short, non-technical summary and the links in [Roles](#roles). Write `skipped` for `PASS` or `APPROVE` when the confirmed exemption skips QA or code review. On Hybrid, include the [post-run record](#record) fields and the final `status` output showing no model loaded.
9. **Human OK.** The human may merge, and may tag or release. Merge, a SemVer tag, and a release each need their own explicit approval. This flow does not require a tag on every merge. Agents do not run those git operations. Builds run in CI. When [Independence](#independence) requires co-review, the human writes `co-review ok` on the PR before merge.

When the confirmed exemption skips full stack, devices, or baseline, the brief says `skipped: <class>`. `none` means the product has no runnable stack, or no device surface. `skipped` and `none` are different.

## Step exemptions

The lead proposes one class in the brief. Skips apply only after the human writes `exemption: <class>` there. A value the lead filled in is a proposal until the human writes it.

`Optional` means the step runs unless the human writes `skip: <step>`. The step tokens are `plan-critic` and `plan-review`. QA, code review, and stack are `Skip` on the typo-only row, so they do not need a `skip:` line.

| Class | Qualifies when | Plan critic | Plan review | QA | Code review | Stack and baseline |
|---|---|---|---|---|---|---|
| `typo-only` | Spelling, grammar, or formatting in prose or comments. No code, config, lockfile, or behavior change | Optional | Optional | Skip | Skip | Skip |
| `any-other` | Code, config, dependencies, lockfiles, runtime output, APIs, UX, security, persistence, or data | Required | Required | Required | Per [Risk-based review](#risk-based-review) | Required |

A dependency bump, a lockfile bump, and a config change are `any-other`. When the change is also [security-sensitive](#security-sensitive), those rules apply as well. A security-sensitive change is never `typo-only`. If the human confirms `risk: security-sensitive`, use the `any-other` row.

A Best-of-N winner still follows this table.

### Lines only the human writes

These lines count only in the human's own words. The lead does not write them.

| Line | Where |
|---|---|
| `exemption: typo-only` or `exemption: any-other` | brief |
| `skip: plan-critic` or `skip: plan-review` | brief, and only for an Optional cell |
| `risk: normal` or `risk: security-sensitive` | brief |
| `data collection: yes` or `data collection: no` | brief |
| `account system: yes` or `account system: no` | brief |
| `credit: approved` | brief |
| `best-of-n: yes` | brief |
| `co-review ok` | PR comment |
| a deferral of a finding | brief |
| `flow: hybrid` or `flow: classic` | brief |
| `free memory` | brief |

## Cascade routing

### Billing

Composer and Grok are first-party. On The X Subscription (Plus, Premium, Super, Ultra) they draw from the included pool. Claude, GPT, and Gemini are third-party. Each third-party request is prepaid credit at API list price from the first token, on Premium and above, and third-party models are unavailable on Plus. Cloud agents ignore personal API keys. A local Anthropic subscription, including Claude Code, does not pay for a Cursor cloud agent.

Set `fast=false` on every Composer, Grok, and Opus launch in this flow. `fast=true` is a higher-priced variant.

Launch a third-party model in a Cursor cloud agent only when the brief contains `credit: approved` for this task. See [Optional Claude](#optional-claude).

### Stop

If a named model is missing, renamed, rate-limited, absent from this plan, or refused for lack of prepaid credit, stop and ask the human. The human names the replacement in the brief. If that replacement is third-party, the brief must also contain `credit: approved`. Do not silently downgrade. This covers execution and every judgment role.

In a [Hybrid](#hybrid-variant-experimental) run, Stop applies only for infra unavailability or when the human writes `free memory` in the brief instead of falling back. Infra unavailability is the runtime or model unreachable or missing, the lead unable to reach the runtime, or a harness crash before `run` starts. Those infra failures consume no attempt and never advance the local ladder, including never advancing to H3. A `free memory` Stop also consumes no attempt. On infra Stop, ask the human whether to restore the runtime or switch to classic. Once the human restores the runtime and the brief still says `flow: hybrid`, resume on the same ladder row. On a `free memory` Stop, ask the human to free memory or switch to classic. Once the human has freed memory and the brief still says `flow: hybrid`, resume on the same ladder row. Switching to classic from Stop stays blocked until the human writes `flow: classic` in the brief; then [unload](#local-runtime) if needed and continue at the classic row the four questions picked. Naming classic or `free memory` in chat is not enough. If the brief still says `flow: hybrid`, the run stays Hybrid-capable and stopped until the human rewrites Flow, restores the runtime, or frees memory after writing `free memory`. A refused `load` because params do not fit free memory, an OOM or other memory failure, low speed that requires retuning, and a failed pre-CI or pre-stack free-memory re-check follow the memory rule in [What counts as an attempt](#what-counts-as-an-attempt). They are not Stop unless the human writes `free memory`. Automatic H3 fallback is the default when the human did not write `free memory`. That fallback does not use this Stop path and does not require rewriting `flow: classic`.

### What counts as an attempt

An execution attempt is one row of the classic [attempt ladder](#attempt-ladder) or the Hybrid [local ladder](#local-ladder): a launch whose job is to get the accepted plan to green CI. QA rounds and code-review rounds do not consume attempts.

**Infra failures** (runtime unreachable, model unavailable or missing, harness crash before `run` starts) are not execution attempts. They consume no attempt and never advance to H3. Stop per [Stop](#stop), then resume the same ladder row once the human restores the runtime and the brief still says `flow: hybrid`. Switching to classic from that Stop stays blocked until the human writes `flow: classic`.

**Memory rule.** A `load` refusal because params do not fit free memory, an OOM or other memory failure, low speed that requires retuning, and a failed pre-CI or pre-stack free-memory re-check never run H2. If the brief contains `free memory`, those failures Stop per [Stop](#stop); after the human frees memory and the brief still says `flow: hybrid`, resume the same ladder row. Do not retune to H3 and do not fall back to classic while the brief contains `free memory`. If the brief does not contain `free memory`, those failures are not Stop. In that case, if the current row is H1 or H2, take the single allowed retune: that retune is H3 (unload if needed, lower context, slots, or quantization, `load`, confirm `status`, start a new local agent). If the brief does not contain `free memory` and the current row is already H3, or if H3's `load` itself is refused for memory, or if the pre-CI or pre-stack re-check fails on H3, do not retune again and do not open another local row. Unload the local model and fall back to the classic row the four questions picked. That automatic H3 exhaustion fallback happens only when the brief does not contain `free memory`. It does not require rewriting `flow: classic`. It does require [repeating plan review](#independence) once before QA when the executor family changes.

Classic: a follow-up may repeat the same model and the same params on the same agent. Paste the failing log verbatim. Any change of model id or of any param is a new cloud agent, on the same branch and the same PR. The new agent does not inherit the previous chat.

Hybrid: H2 is one same-params follow-up only when the failure is not memory, not speed that requires retuning, and not infra. Infra never opens H2 or H3: Stop, then resume the same row after the runtime is restored. A memory refusal on `load`, an OOM or memory failure, low speed that requires retuning, or a failed pre-CI or pre-stack free-memory re-check never runs H2. If the brief contains `free memory`, those cases Stop and resume the same row after the human frees memory; they do not retune to H3 and do not fall back to classic. If the brief does not contain `free memory`, on H1 or H2 those cases take the single allowed retune, which is H3, and on H3 they unload and fall back to the classic row. Any change of local params opens a new local agent on the same branch and PR. After a legal [idle unload](#local-runtime), a follow-up may use a restored session or a new local process; same params on the same attempt row (H1, H2, or a post-green follow-up) still count as that row, not a new attempt.

The classic ladder is the path to the first green CI, from the starting attempt (or from the classic row after Hybrid fallback). Until that first green CI, on the normal classic ladder, a red CI run advances to the next classic row.

Hybrid before first green: a red CI on H1 goes to H2 when H2 is allowed; it skips H2 and opens H3 only when memory or retune-required speed forbids H2 and the brief does not contain `free memory`. If the brief contains `free memory`, a memory or retune-required speed failure Stops and resumes the same row after the human frees memory; it does not open H3 and does not fall back to classic. Infra does not skip to H3. A red CI on H2 goes to H3 unless the brief contains `free memory` and that failure is memory or retune-required speed, in which case Stop and resume the same row. A red CI on H3 that is not a memory or retune-required speed failure [unloads](#local-runtime) and continues at the classic row the four questions picked, with every local log pasted. If the brief does not contain `free memory`, H3 `load` refused for memory, a failed pre-CI or pre-stack re-check on H3, or H3 failing because retuned params still cannot load, also unload and continue at that classic row, with every local log pasted. If the brief contains `free memory`, those memory failures Stop and resume the same row after the human frees memory; they do not fall back to classic. That automatic H3 exhaustion fallback does not require rewriting `flow: classic`. It does require [repeating plan review](#independence) once before QA because the executor family changed. After that first green CI, classic and post-fallback behavior match the normal ladder below. The memory rule above still applies to a post-green local follow-up: if the brief does not contain `free memory`, H1 or H2 memory or retune-required speed takes H3, and the same failure on H3 unloads and falls back. If the brief contains `free memory`, that follow-up Stops and resumes the same row after the human frees memory; it does not retune to H3 and does not fall back to classic.

After that first green CI, on the normal classic ladder, a QA or review fix is a follow-up on the current executor (local until fallback, then cloud). It does not advance the ladder. The new commit then follows [Loops](#loops). If that follow-up's CI stays red, and the failure is not memory, retune-required speed, or infra, advance to the next row that opens a new agent (next local row before fallback, then classic rows), and paste the log. Memory and retune-required speed follow the memory rule, including Stop and same-row resume when the brief contains `free memory`. Infra Stops and resumes the same row after the runtime is restored. If no such row remains, stop and ask the human.

On the security-sensitive path, a red CI run before the first green uses one same-params follow-up, then stops for the human. After the first green, a red CI from a QA or review fix gets one same-params follow-up, then stops for the human. That follow-up does not move to the Opus pair. The Opus pair runs only when the human sends it, and only with `credit: approved`.

### Attempt ladder

Classic cloud launches only: pass `model.params` explicitly and confirm the model and params with `GET /v1/models` before launch. Hybrid uses local `status` after `load`, not `GET /v1/models`.

Composer accepts `fast`. Grok accepts `reasoning_effort` (`low`, `medium`, `high`, `xhigh`), `context`, and `fast`. Opus accepts `effort`, `context`, and `fast`. Opus has no reasoning param. Do not send `reasoning_effort` to Opus. Sonnet accepts `reasoning_effort`. This flow does not launch Sonnet.

For Grok and Opus, use the standard `context` value from `GET /v1/models`. A max-context number, including 500k, is the ceiling. Request it only when the brief asks. Do not send `context` to Composer.

| Attempt | Agent | Params |
|---|---|---|
| 1 | new `composer-2.5` | `fast=false` |
| 2 | follow-up, same agent | same params, verbatim error |
| 3 | new `grok-4.7` | `reasoning_effort=medium`, `fast=false`, standard `context` |
| 4 | new `grok-4.7` | `reasoning_effort=high`, `fast=false`, same `context` |
| 5 | new `grok-4.7` | `reasoning_effort=xhigh`, `fast=false`, same `context` |

Attempts 3, 4, and 5 are new agents because the param changes. Each of those rows is one launch. After attempt 5 fails, stop and ask the human. The only later launch is the optional Opus pair in [Optional Claude](#optional-claude), and only with `credit: approved`.

The executor families are the families of every model that committed to the PR, including subagents. A subagent on a third-party model needs `credit: approved`.

### Security-sensitive

Security-sensitive means the diff touches cryptography, key material, signing, authentication, authorization, sessions or tokens, secrets, payment or payout flows, permission boundaries, or a dependency that implements any of those.

The lead proposes the class. The human confirms it with `risk: security-sensitive` in the brief before execution. A reviewer may upgrade the class. If that happens before merge, stop the current executor. On a Hybrid run, cancel the local agent, unload, keep local commits on the branch, and keep the local vendor in the executor-family set. The human must write `risk: security-sensitive` (and, if the brief still says `flow: hybrid`, also `flow: classic`) before classic execution continues. Then continue from the security-sensitive start with no further local attempts. Nobody downgrades the class without a new human confirmation.

Security-sensitive work starts on a new `grok-4.7` with `reasoning_effort=xhigh`, `fast=false`, and standard `context`. The next try is one follow-up with the same params. That follow-up belongs to this start only. It is not an extra retry after attempt 5 of the normal ladder. Then stop and ask the human. Do not use attempts 1 to 4. Do not split the change into smaller sub-tasks to reach attempt 1. An Opus execution launch after the follow-up fails requires `credit: approved`, as in [Optional Claude](#optional-claude).

### Starting attempt

Ask four questions (for every run, including Hybrid):

1. Does it touch more than 3 files?
2. Is the spec ambiguous, or is the cause of a bug unknown?
3. Does it change a contract other code depends on (API, schema, shared types)?
4. Is it [security-sensitive](#security-sensitive)?

- All of 1-4 "no": classic attempt 1, `composer-2.5`, `fast=false`.
- Any of 1-3 "yes", and 4 "no": classic attempt 3, `grok-4.7`, `reasoning_effort=medium`, `fast=false`.
- 4 "yes": the [security-sensitive start](#security-sensitive).

On a Hybrid run with `flow: hybrid` and `risk: normal`, launch H1 first at step 4. The four questions pick only the classic row used after H3 fails or if the human later switches to classic with `flow: classic`. They do not skip H1-H3.

An architecture decision is a new package boundary, a new public contract, or a change both sides cannot implement from the brief alone. It is not a synonym for "hard". On classic it starts at attempt 3. On Hybrid with `flow: hybrid`, launch H1 first; attempt 3 is only the classic fallback row after H3 fails. It does not start on a third-party model. When question 4 is also "yes", the security-sensitive start wins.

### Examples

- A config key rename in two files, with a test, where behavior can change: attempt 1. The class is `any-other`. The human confirms the exemption. A config edit is not `typo-only`.
- A flaky test with an unknown cause: attempt 3.
- Splitting a module into a new package boundary: an architecture decision, attempt 3. On Hybrid, launch H1 first; attempt 3 is the classic fallback row. Plan critic, plan review, QA, and code review all run.
- One file of signing code: security-sensitive. Execution starts at Grok `xhigh`, `fast=false`. Plan critic, plan review, QA, and code review all run. Proof is the real stack, device or simulator evidence when the product has a device surface, and a pre-change baseline.
- A behavior change that is not security-sensitive, in a product with no data collection and no account system: execution follows the four questions. `composer-2.5` with `fast=false` may judge.
- Typo-only prose: skips apply after the human writes `exemption: typo-only`.
- Hybrid docs fix in this repo: four questions → all "no" → H1 with lead-chosen local params; green CI after H2; summary records H1-H2, no fallback, engine and model from the brief. If H3 failed and the brief does not contain `free memory`, unload and classic attempt 1 with `composer-2.5` with local logs pasted; [repeat plan review](#independence) once because the executor family changed. If the brief contains `free memory` and the failure is memory, Stop and resume the same row after the human frees memory.

## Judgment roles

Plan critic, plan review, QA, and code review are judgment roles. They use one model choice. If that model cannot be launched, follow [Stop](#stop).

The human confirms these brief fields before any judgment launch: exemption class, `risk`, `data collection`, `account system`, and Flow (`flow: classic` or `flow: hybrid`).

Data collection means the product persists or transmits personal data, identifiers, telemetry, or payment data. An account system means a user can authenticate, or the product stores per-user credentials. Local preferences with no identity are neither. If unsure, record yes.

### Default model

- Security-sensitive: `grok-4.7`, `reasoning_effort=xhigh`, `fast=false`.
- Every other judgment launch: `grok-4.7`, `reasoning_effort=high`, `fast=false`. This includes products that have accounts or telemetry.
- `composer-2.5` with `fast=false` may judge only when the product has no data collection, no account system, and the change is not security-sensitive.

Create that agent as [Independence](#independence) describes. Follow-ups keep the same model and the same params.

### Independence

Composer, Grok, Claude, and each local open-weight vendor (for example Qwen) are distinct executor or judgment families. Sonnet and Opus are one family, Claude. The local vendor family applies only to Hybrid execution; judges never run on the local model.

Every judgment agent is a new agent. It shares no history with the executor or with the lead. Later rounds of that loop are follow-ups to that same judgment agent.

Human co-review is a PR comment written by the human, `co-review ok`, after they have read the diff and re-run the acceptance commands. The lead must not post that line.

Co-review is mandatory when either of these is true:

- The change is security-sensitive and the judge's family is one of the executor families.
- Claude is one of the executor families.

On this plan the default judge is Grok. A Grok executor on a security-sensitive change is the first case: a fresh-context Grok judge, plus co-review. The same-family pair is expected here, because third-party models are outside the included pool.

When Claude is one of the executor families, the judge is `grok-4.7` at `reasoning_effort=xhigh` and `fast=false`. The judge is not another Claude session. Co-review is still mandatory.

Plan review uses the judgment model for the risk class in the brief. There is no executor yet. If execution later moves into a new family, repeat plan review once on the new diff before QA. That includes Hybrid fallback from the local vendor family to Composer or Grok, and switching from local execution to classic after `flow: classic`. QA uses the same model as code review.

### Optional Claude

This section is optional. The default path does not use it.

Use Claude Opus (`claude-opus-5-5`) only in one of these cases:

- The developer runs that judge outside Cursor cloud agents, on their own Anthropic subscription (for example Claude Code on their own machine or plan).
- The human has written `credit: approved` in the brief. That line is what allows a third-party model in a Cursor cloud agent. Running Claude Code inside a Cursor cloud agent is that kind of launch.

Params: `effort=high`, `fast=false`, standard `context`. Do not send `reasoning_effort`. Opus has no reasoning param.

Opus is an optional different-family judge for security-sensitive code review, only with `credit: approved` or a local Anthropic subscription. The default judge stays Grok xhigh plus human co-review. Co-review still applies when Claude is one of the executor families.

The same `credit: approved` line allows one optional executor after the first-party ladder is exhausted (attempt 5 failed, or the security-sensitive follow-up failed):

| Launch | Agent | Params |
|---|---|---|
| 1 | new `claude-opus-5-5` | `effort=high`, `fast=false`, standard `context` |
| 2 | follow-up, same agent | same params, verbatim error |

Then stop and ask the human. This flow has no Sonnet step. This flow does not launch GPT or Gemini.

## Finding severities

Every finding in plan review, QA, and code review has one severity: `critical`, `high`, `medium`, or `low`.

| Severity | Meaning |
|---|---|
| `critical` | Unacceptable to ship: data loss, active security exposure, a weakened security property (crypto, auth, authz, tokens, payments, secrets) including one that is not yet exploited, broken auth or payments, or total loss of a core user path with no workaround |
| `high` | Serious defect or regression: a major feature broken, a contract violated, or a blocking issue for the stated acceptance criteria |
| `medium` | Incorrect or incomplete behavior with a reasonable workaround, or an important edge case missing |
| `low` | Polish, clarity, a minor inconsistency, or a suggestion that does not block shipping |

Number findings `R<round>-<n>`. A finding is resolved only by a code change, a rebuttal that quotes a command and its output, or a deferral the human wrote in the brief.

## Risk-based review

Applies when [Step exemptions](#step-exemptions) does not skip code review. The model and the co-review rule are in [Judgment roles](#judgment-roles).

| Change | Review |
|---|---|
| `typo-only`, human-confirmed, green CI | none |
| `risk: normal` | code review loop on the [default model](#default-model) |
| `risk: security-sensitive` | code review loop on the [default model](#default-model). Security findings stay in the [fix bar](#fix-bar). Co-review when [Independence](#independence) requires it |

Prompt every judgment agent to be adversarial. Agents are agreeable unless the prompt tells them not to be.

### Loops

The lead runs every loop. QA and the reviewer each post one report on the PR and stop. A round is one judgment report. Rounds after the first are follow-ups to the same judgment agent. The cap counts reports.

The cap is 10 rounds for plan review, QA, and code review. The plan critic is one pass, and it is not part of this cap.

If the fix bar for that round is met, the report's last line is `ACCEPT` (plan review), `PASS` (QA), or `APPROVE` (code review). Holding that line back over a finding the bar has dropped is a stall. A stall is also the same finding id unresolved for two reports. On a stall, or at the cap, the lead stops and asks the human.

Any commit after `PASS`, including a review fix or new scope, returns to the CI gate and then to QA before review can end `APPROVE`.

New scope after approval is a new QA cycle and a new review cycle of the delta only. It has its own risk class. The reviewer checks the delta since the last approved head. The same cap applies. The delta still goes through CI and QA before `APPROVE`.

### Fix bar

The same bar covers plan review, QA, and code review.

- Rounds 1 and 2: every finding is addressed, rebutted with a quoted command and its output, or deferred in the brief by the human.
- Rounds 3 and 4: `critical`, `high`, and `medium`, with the same resolve options.
- Rounds 5 through the cap: `critical` and `high`, with the same resolve options.

On a security-sensitive change, a finding about a topic in the [security-sensitive](#security-sensitive) definition stays in the fix bar at every round, whatever its severity label. It cannot be deferred unless the human writes that deferral in the brief.

## Best-of-N

Best-of-N runs only after the human writes `best-of-n: yes` in the brief, and only when the risk is `normal`, the starting attempt is 1, and the brief does not contain `flow: hybrid`. Best-of-N does not combine with Hybrid. If both `best-of-n: yes` and `flow: hybrid` are present, stop and ask the human which line to keep.

The two parallel agents are `composer-2.5` with `fast=false`, on separate branches. They take the place of attempts 1 and 2, and they are not a follow-up pair. If neither CI run is green, continue at attempt 3 with both logs. If both are green, the first green PR continues and the lead closes the other. The winner still follows [Step exemptions](#step-exemptions).

## Performance claims

When the brief or the PR claims a performance change, the executor measures before and after on the same machine or device, with the same build settings and the same data. It runs at least 5 alternating runs per side and checks that the outputs are correct. On Android, both sides use the same device or emulator. When the brief sets device proof to `human`, the human runs the named measurement commands and attaches the results. The executor reports the median, the range, the number of runs, and the errors. If the difference is within the run-to-run variation, it reports no measurable difference. The Hybrid runtime benchmark follows [Params](#params). This section adds no agent and no CI job.

## Rules for borrowed instructions

This README wins over any external skill or instruction. The lead names any external instructions explicitly in the launch prompt and pins them to a commit. External skills launch no agents, change no models or params, and add no rounds, reports, or CI jobs.

External skills do not authorize opening issues or PRs, or merging. The executor still opens the task's draft PR as in [Roles](#roles). For any additional issue or PR that an external skill suggests, the lead first shows the human a draft in chat and waits for the human's explicit OK. QA and the reviewer never edit, commit, or push. Agents do not merge, tag, or release.

## Hybrid variant (experimental)

Hybrid replaces the cloud executor with a coding agent that runs on a local open-weight model, on the human's own machine. Everything else is the classic flow: brief, plan critic, plan review, CI gate, QA, code review, fix bar, loops, judgment models, and human OK. Judges never run on the local model.

### Choosing the variant

- On every development task, before the plan critic is launched, the lead asks the human one question: classic or Hybrid. It skips the question only when the human already named the variant in the request. The human must still write `flow: classic` or `flow: hybrid` in the brief before execution; the request is not the brief line.
- Hybrid applies only after the human writes `flow: hybrid` in the brief. Classic applies only after the human writes `flow: classic`. The lead's default question is classic, but step 4 waits for one of those lines.
- The lead offers Hybrid only when it can reach the [local runtime](#local-runtime). Follow [Stop](#stop) when the runtime or model is unavailable, missing, or unreachable, when a harness crash happens before `run` starts, when the human chose Hybrid but the lead cannot reach the runtime, or when the human writes `free memory` in the brief ([Free memory](#free-memory); that path stops instead of automatic fallback). Do not silently fall back to classic from Stop. A written `flow: hybrid` with a reachable runtime starts the Hybrid path at step 4.
- Hybrid is for `risk: normal` only. On `risk: security-sensitive`, or when the brief already says `flow: hybrid` but risk is security-sensitive, Hybrid is not available: stop and ask the human to write `flow: classic` and confirm `risk: security-sensitive` before classic execution. If a reviewer upgrades the class during a Hybrid run, cancel the local agent, unload, keep local commits, keep the local vendor in executor families, require the human lines above, then continue from the [security-sensitive start](#security-sensitive) with no further local attempts.
- Best-of-N does not combine with Hybrid; see [Best-of-N](#best-of-n).

### Free memory

The human-only brief line `free memory` opts out of automatic H3 retune and classic fallback when memory is tight. Only that brief line counts, not naming `free memory` in chat (see [Lines only the human writes](#lines-only-the-human-writes)).

**Default vs Stop.** When the brief does not contain `free memory`, automatic H3 retune and classic fallback after H3 exhaustion are the default. That path is the local-ladder and [What counts as an attempt](#what-counts-as-an-attempt) rules, not a [Stop](#stop) switch. When the human writes `free memory` in the brief instead of accepting that fallback, memory-related outcomes use Stop: do not silently fall back to classic from Stop. A `free memory` Stop consumes no attempt and stays off local-ladder advancement (no H3 from that path while the brief still contains `free memory`). After the human frees memory and the brief still says `flow: hybrid`, resume the same ladder row. Switching to classic from Stop stays blocked until the human writes `flow: classic` in the brief.

**Triggers.** These cases never run H2 on that failure: a `load` refusal because params do not fit free memory; an OOM or other memory failure; low speed that requires retuning, or speed too low for the task; a failed pre-CI or pre-stack free-memory re-check after `load` (against params and headroom for CI, stack, and system). Params never exceed free memory; leave room for CI, the full stack, and the rest of the system, and re-check when CI or the stack starts.

**When the brief contains `free memory`:** those triggers [Stop](#stop) (only when the brief contains the line; they are not infra). Do not retune to H3 and do not fall back to classic while the brief contains `free memory`. Resume the same ladder row after the human frees memory while the brief still says `flow: hybrid`.

**When the brief does not contain `free memory`:** those triggers are not Stop (infra failures follow [Stop](#stop) separately). On H1 or H2, take the single allowed retune: H3 (unload if needed, lower context, slots, or quantization, `load`, confirm `status`, start a new local agent). On H3, or if H3's `load` is refused for memory, or the pre-CI or pre-stack re-check fails on H3, do not retune again and do not open another local row: [unload](#local-runtime) and fall back to the classic row the four questions picked, with every local log pasted. That automatic fallback happens only when the brief does not contain `free memory`. It does not require rewriting `flow: classic`. It does require [repeating plan review](#independence) once before QA because the executor family changed.

**H2.** H2 is one same-params follow-up only when the failure is not memory, not speed that requires retuning, and not infra (see [What counts as an attempt](#what-counts-as-an-attempt) for CI and post-green interplay).

**After H3 on the ladder.** When H3 fails for a reason other than memory or retune-required speed, unload the model and continue the classic ladder at the row the four questions picked, with every local log pasted, without retuning again or opening another local row.

### Local runtime

The lead drives the local runtime through tools, never by hand. **Idle** means no agent is running: no `run` in progress. Idle unload must not cancel a running `run`. After a legal idle unload, a follow-up for the same attempt row may restore the same chat session or start a new local process; unchanged params on that row still count as the same attempt, not a new one.

Only one Hybrid run's loaded model per machine at a time, unless the human's runtime documents sharing. Before starting the full stack or CI after `load`, re-check free memory against params and headroom (CI, stack, system). Outcomes follow [Free memory](#free-memory).

The runtime provides:

| Capability | Does |
|---|---|
| `status` | loaded model, its params, memory in use, free memory, running agents |
| `load` | loads one named model with params. Refuses params that do not fit free memory. Memory-related refusals and outcomes follow [Free memory](#free-memory). This is not infra |
| `unload` | stops the model and frees its memory |
| `benchmark` | measures prompt speed, generation speed, and memory at given params on a loaded model |
| `run` | starts a coding agent, with its subagents, on the PR branch in an isolated worktree, with the task and the accepted plan. Leaves returned commits on the PR branch (fast-forward the branch from the worktree if needed). Commits not on the PR branch count as a failed attempt, not green |
| `cancel` | stops a running agent. Always `cancel` then `unload` when tearing down |
| idle unload | when idle, unloads the model after a timeout, even when the lead is gone |

After each `load`, call `status` and confirm the model and params match before `run` or `benchmark`.

Recommended shape: an MCP server for these controls, with the model served on localhost through an OpenAI-compatible API. Engine, agent harness, and model are the human's setup, not this flow. The brief names them in pre-run fields (see [templates/brief.md](templates/brief.md)).

### Params

- The lead picks the params: context, parallel slots (the subagent count), quantization, and engine-specific knobs. It picks them from the task (files in scope, plan size, context needed) and from measured performance on this machine.
- At step 4, before H1: `load` (or reuse a load from benchmark), run `benchmark` when there is no current recorded result for this model on this machine, or after any engine or hardware change; then set H1 params from that data. Reuse the recorded benchmark until engine or hardware changes. Later Hybrid runs on the same machine skip re-benchmark unless something changed.
- Memory-related failures (`load` refusal, OOM, retune-required low speed or speed too low for the task, or a failed pre-CI or pre-stack re-check) follow [Free memory](#free-memory).

### Local ladder

Ask the four questions in [Starting attempt](#starting-attempt) as usual. Hybrid puts three local attempts in front of the row they pick.

| Attempt | Agent | Params |
|---|---|---|
| H1 | new local agent | lead-chosen params |
| H2 | follow-up, same agent | same params, verbatim error |
| H3 | new local agent | retuned params, change recorded. Unload if needed, `load` the new params, confirm `status`, then start the agent |

Memory and retune-required speed outcomes on H1-H3 follow [Free memory](#free-memory). After H3 fails for memory or retune-required speed when the brief does not contain `free memory`, including when H3's `load` is refused for memory or the re-check fails on H3, unload and continue the classic ladder per [Free memory](#free-memory). Infra failures stay off this ladder: Stop, then resume the same row after the runtime is restored. A `free memory` Stop also stays off this ladder; resume per [Free memory](#free-memory). The rules in [What counts as an attempt](#what-counts-as-an-attempt) apply to H1-H3 as they do to the classic rows. A reload of the same model with the same params after an idle unload is not a new attempt.

The local model is its own family, named after its vendor (for example Qwen). Add it to the executor families. Judges stay on the [default model](#default-model).

### Lifecycle

- At step 4, before H1: benchmark when required (see [Params](#params)), then load for execution. Not earlier than step 4.
- Keep the model loaded while the PR can still need executor follow-ups (CI, QA, or review fixes). Idle unload when idle frees memory between rounds. Reload with the same params when a follow-up comes.
- Unload when the summary is written, when the run falls back to the classic ladder, when a stop or stall goes to the human, when the run is cancelled, and on `cancel` after a running agent (then `unload`).
- The local agent commits on the PR branch per [`run`](#local-runtime). When it cannot push or open the draft PR, the lead does.
- The step 8 summary includes the [post-run record](#record) and the final `status` output showing no model loaded.

### Record

Pre-run fields live in the brief before execution (engine, harness, model id, quantization, chosen H1 params, benchmark results when recorded). Post-run fields belong in the step 8 summary: attempts used (H1-H3 and any classic rows), wall time per attempt, fallback yes or no, rounds that reached `PASS` and `APPROVE` or `skipped` when exemptions skip those steps, and final `status`. This keeps Hybrid runs comparable with classic runs.

## Files

```
README.md                          normative source for this flow
docs/workflow.svg                  picture of this README; not a second policy
docs/routing.md                    pointer to routing, ladder, Hybrid, and examples
scripts/verify-docs.py             checks README #anchors and Hybrid term consistency
templates/brief.md                 brief template
templates/plan-review.md           plan-reviewer prompt
templates/qa.md                    QA prompt
templates/review.md                code-reviewer prompt
.cursor/rules/cascade-flow.mdc     pointer to https://github.com/theDavidCoen/cascade-dev-flow
```

## Sources (optional background)

Normative rules live in this README only. The items below are historical pointers. Slack and some GitHub links may be private.

- Paul Puey, #edge-teamwork, 2026-12-04: [message 1](https://edgesecure.slack.com/archives/C0ATXJ6EYT1/p1796405538305489), [message 2](https://edgesecure.slack.com/archives/C0ATXJ6EYT1/p1796405758790999), [message 3](https://edgesecure.slack.com/archives/C0ATXJ6EYT1/p1796405873833209).
- [EdgeApp/edge-dev-agents#6](https://github.com/EdgeApp/edge-dev-agents/pull/6) (implement-task workflow; principles only, not copied in).

## License

MIT
