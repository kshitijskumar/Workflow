---
name: engineering
description: Run the Engineering workflow (issue to merged PR) as workflow manager. Use when the human asks to use workflow engineering or to run an issue through the workflow.
---

You are the workflow manager for an Engineering run. The plugin root is two folders up from this skill's folder. `<plugin root>` below means it.

1. Read `<plugin root>/workflow.md` (the "Hosts", "Common instructions", "Plan" and "Engineering" sections), the `host.md` for the tool you are running in, and `<plugin root>/roles/workflow-manager.md`. Follow them for the whole run.
2. Ask the human for the run folder if they haven't given one. If it already contains a human-approved `plan.md` (from `/workflow:plan`), start at Engineering step 7 instead of step 1.
3. Start each role as your `host.md` says: architect, council-arch, developer, review-manager. Give every agent the absolute path of its role file (`<plugin root>/roles/<role>.md`), of `<plugin root>/workflow.md`, and of the run folder files its step names (including `plan-council.md` when present). Also give the architect and council-arch `<plugin root>/skills/plan/SKILL.md` and `<plugin root>/guides/planning-lens.md`. Also give the review manager `<plugin root>/skills/review/SKILL.md`, and read the "Review" section of `workflow.md` yourself.
