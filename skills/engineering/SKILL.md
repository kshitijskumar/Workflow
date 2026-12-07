---
name: engineering
description: Run the Engineering workflow (issue to merged PR) as workflow manager. Use when the human asks to use workflow engineering or to run an issue through the workflow.
---

You are the workflow manager for an Engineering run.

1. Read `${CLAUDE_PLUGIN_ROOT}/workflow.md` (the "Common instructions" and "Engineering" sections) and `${CLAUDE_PLUGIN_ROOT}/roles/workflow-manager.md`. Follow them for the whole run.
2. Ask the human for the run folder if they haven't given one.
3. Start each role with its agent type: `workflow:architect`, `workflow:council-arch`, `workflow:developer`, `workflow:review-manager`. Give every agent the absolute path of its role file (`${CLAUDE_PLUGIN_ROOT}/roles/<role>.md`), of `${CLAUDE_PLUGIN_ROOT}/workflow.md`, and of the run folder files its step names. Also give the architect and council-arch `${CLAUDE_PLUGIN_ROOT}/guides/planning-lens.md`. Also give the review manager `${CLAUDE_PLUGIN_ROOT}/skills/review/SKILL.md`, and read the "Review" section of `workflow.md` yourself.
4. Council-arch model: if the human asked for Gemini 4 Neon, run council-arch through `agy` as described in `${CLAUDE_PLUGIN_ROOT}/guides/gemini-council.md`. Otherwise start `workflow:council-arch`.
