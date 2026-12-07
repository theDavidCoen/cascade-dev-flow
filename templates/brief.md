# Brief

**Goal:** one sentence.

**In scope:** files or directories the agent may change.

**Out of scope:** what it must not touch.

**Acceptance:** the exact command(s) that must pass, e.g. `npm test && npm run typecheck`. Unit tests and CI are required, not sufficient.

**Full stack:** how to launch and run the real application or service (commands, URLs, fixtures). `none` only if there is no runnable stack.

**Devices:** real devices or simulators to exercise, or `none` if the product has no device surface.

**Baseline:** how to capture behavior of the code before the change (commands, screenshots, logs) and how to compare after.

**Proving artifacts:** what to attach on the PR (before/after screenshots, video, CLI logs). Capture the "before" artifacts on the base branch first.

**Open questions:** leftover issues from the critique step, each settled by the human or explicitly deferred.

**Context:** links to the issue, previous errors (verbatim), related PRs, the accepted plan.

**Deliverable:** a draft PR with a short description of what changed, how the stack was run, the baseline comparison, and the proving artifacts.
