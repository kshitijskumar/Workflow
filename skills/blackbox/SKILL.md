---
name: blackbox
description: Run a post-merge Blackbox audit on a completed Engineering run to identify stage escapes, shared blind spots, gate trust signals, and 0-3 concrete learnings. Use after an Engineering PR is merged or a session closes.
---

The plugin root is two folders up from this skill's folder. `<plugin root>` below means it.

1. Read `<plugin root>/roles/blackbox.md` and the "Blackbox" section of `<plugin root>/workflow.md`, and follow them for the whole session.
2. If the human did not give the run folder (and optional PR# or branch), ask for them.
