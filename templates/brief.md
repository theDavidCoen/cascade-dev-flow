# Brief

The human confirms every field marked (human) before the plan critic is launched, and before execution. Exemption, Risk, and Product signals pick the judgment model. The lead may propose a value. A proposal is not a confirmation. Lines only the human may write are listed in the README under Step exemptions.

**Goal:** one sentence.

**In scope:** files or directories the agent may change.

**Out of scope:** what it must not touch.

**Exemption (human):** proposed class, `typo-only` or `any-other`. Skips apply only after the human writes `exemption: <class>`. Confirm this field, Risk, and Product signals before the plan critic is launched.

**Risk (human):** `normal` or `security-sensitive`. Execution waits for `risk: <class>` written by the human. The definition is in the README.

**Product signals (human):** `data collection: yes|no` and `account system: yes|no`. Definitions are in the README. If unsure, write yes.

**Flow (human):** `flow: classic` or `flow: hybrid`. The lead asks before the plan critic is launched. Without this line the run is classic. Hybrid is for `risk: normal` only.

**Execution:** model id, params, and the starting attempt from the README ladder. Set `fast=false`.

**Local runtime (Hybrid only):** engine, agent harness, model id and quantization, chosen params, benchmark results. After the run: attempts used (H1-H3 and any classic rows), wall time per attempt, fallback yes or no, and the final `status` showing no model loaded.

**Judgment:** model id and params from the README. The human writes `credit: approved` when a Cursor cloud agent will run a third-party model.

**Best-of-N (human):** `best-of-n: yes` when the human wants it. Otherwise omit.

**Acceptance:** the commands that must pass. Acceptance commands are required. List a missing lint or typecheck script as `absent`. Do not invent a job the repo does not have.

**Full stack:** how to launch and run the real application (commands, URLs, fixtures). Required when the confirmed exemption says so. When that class skips it, write `skipped: <class>`. Write `none` only when there is no runnable stack.

**Devices:** real devices or simulators to exercise. Required when the confirmed exemption says so. When that class skips them, write `skipped: <class>`. Write `none` only when the product has no device surface.

**Device proof:** `cloud` or `human`. Use `human` when the proof needs a device or a simulator this Linux cloud agent cannot run. Name the commands the human runs and the artifacts they attach. QA fails the PR if those artifacts are missing.

**Baseline:** how to capture behavior before the change and how to compare after. Required when the confirmed exemption says so. When that class skips it, write `skipped: <class>`.

**Proving artifacts:** what to attach on the PR. When a baseline is required, capture the "before" artifacts on the base branch first.

**Open questions:** leftover issues from the critique, each settled by the human or explicitly deferred in this brief.

**Context:** links to the issue, previous errors pasted verbatim, and related PRs.

**Accepted plan:** full text below, or a path in this branch. A private chat link does not count. Paste or commit the plan before execution.

**Deliverable:** a draft PR. The description says what changed, how the stack was run, the baseline comparison, and the proving artifacts.
