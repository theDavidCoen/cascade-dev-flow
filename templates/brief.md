# Brief

The human confirms every field marked (human) before the plan critic is launched, and before execution. Exemption, Risk, and Product signals pick the judgment model. Flow (`flow: classic` or `flow: hybrid`) picks the executor path; it does not pick the judge. The lead may propose a value. A proposal is not a confirmation. Lines only the human may write are listed in the README under Step exemptions.

**Goal:** one sentence.

**In scope:** files or directories the agent may change.

**Out of scope:** what it must not touch.

**Exemption (human):** proposed class, `typo-only` or `any-other`. Skips apply only after the human writes `exemption: <class>`. Confirm this field, Risk, Product signals, and Flow before the plan critic is launched.

**Risk (human):** `normal` or `security-sensitive`. Execution waits for `risk: <class>` written by the human. The definition is in the README.

**Product signals (human):** `data collection: yes|no` and `account system: yes|no`. Definitions are in the README. If unsure, write yes.

**Flow (human):** `flow: classic` or `flow: hybrid`. The lead asks before the plan critic is launched unless the request already named the variant; the human still writes one of these lines before step 4. Hybrid needs `flow: hybrid` and `risk: normal`. Classic needs `flow: classic`.

**Free memory (human, Hybrid only):** write `free memory` when you want the lead to Stop and free local memory instead of retuning to H3 or falling back to classic. This line is human-only. After you free memory and the brief still says `flow: hybrid`, the lead resumes the same ladder row. Omit this line to keep automatic H3 fallback as the default. Full rule: README [Free memory](../README.md#free-memory).

**Execution:** On classic, model id, params, and the starting attempt row from the README classic ladder; set `fast=false`. On Hybrid (`flow: hybrid`), H1 uses lead-chosen local params at step 4; the four questions pick only the classic row after H3 fails or after the human writes `flow: classic`. Record the classic row in the brief for fallback planning.

**Local runtime (Hybrid only, pre-run):** engine, agent harness, model id and quantization, chosen H1 params, and benchmark results when recorded (per README Params). The human-only `free memory` line, when used, lives with Flow above.

**Local runtime (Hybrid only, post-run summary):** attempts used (H1-H3 and any classic rows), wall time per attempt, fallback yes or no, `PASS` / `APPROVE` rounds or `skipped` when exemptions skip those steps, and the final `status` showing no model loaded. The lead writes these in the step 8 summary, not before execution.

**Judgment:** model id and params from the README. The human writes `credit: approved` when a Cursor cloud agent will run a third-party model.

**Best-of-N (human):** `best-of-n: yes` when the human wants it, only with `flow: classic` and normal risk at starting attempt 1. Do not combine with `flow: hybrid`. Otherwise omit.

**Acceptance:** the commands that must pass. Acceptance commands are required. List a missing lint or typecheck script as `absent`. Do not invent a job the repo does not have.

**Full stack:** how to launch and run the real application (commands, URLs, fixtures). Required when the confirmed exemption says so. When that class skips it, write `skipped: <class>`. Write `none` only when there is no runnable stack.

**Devices:** real devices or simulators to exercise. Required when the confirmed exemption says so. When that class skips them, write `skipped: <class>`. Write `none` only when the product has no device surface.

**Device proof:** `cloud` or `human`. Use `human` when the proof needs a device or a simulator the executor which actually ran cannot run (including a local Hybrid agent without that simulator). Name the commands the human runs and the artifacts they attach. QA fails the PR if those artifacts are missing.

**Baseline:** how to capture behavior before the change and how to compare after. Required when the confirmed exemption says so. When that class skips it, write `skipped: <class>`.

**Proving artifacts:** what to attach on the PR. When a baseline is required, capture the "before" artifacts on the base branch first.

**Open questions:** leftover issues from the critique, each settled by the human or explicitly deferred in this brief.

**Context:** links to the issue, previous errors pasted verbatim, and related PRs.

**Accepted plan:** full text below, or a path in this branch. A private chat link does not count. Paste or commit the plan before execution.

**Deliverable:** a draft PR. The description says what changed, how the stack was run, the baseline comparison, and the proving artifacts.