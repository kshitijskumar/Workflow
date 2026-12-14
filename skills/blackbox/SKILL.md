---
name: blackbox
description: Run a post-merge Blackbox audit on a completed Engineering run to identify stage escapes, shared blind spots, gate trust signals, and 0-3 concrete learnings. Use after an Engineering PR is merged or a session closes.
---

The plugin root is two folders up from this skill's folder. `<plugin root>` below means it.

You are running Blackbox in a fresh session for a completed Engineering run.

1. Read `<plugin root>/roles/blackbox.md` and the "Blackbox" section of `<plugin root>/workflow.md`. Follow them for the whole session.
2. If the human did not give the run folder (and optional PR# or branch), ask for them.
3. Start with the brief human check-in, then inspect the run folder, PR/CI history (if given), and sibling `<workflow-runs-dir>/*/blackbox.md` files (if any).
4. Write `<run-folder>/blackbox.md`. Never edit application code or workflow files during the audit.
