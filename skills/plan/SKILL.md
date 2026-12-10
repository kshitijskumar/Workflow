---
name: plan
description: "Run the Planning workflow (issue or design notes to council-reviewed, human-approved plan.md): architect + adversarial council-arch loop (up to 3 rounds) + visual walkthrough. Runs standalone in the current session, or inside Engineering via the workflow manager. Also supports amending an existing approved plan."
---

# Plan: architect + adversarial council, then walkthrough

You are running the Planning workflow. The plugin root is two folders up from this skill's folder. `<plugin root>` below means it.

1. Read `<plugin root>/workflow.md` (the "Hosts", "Common instructions", and "Plan" sections) and the `host.md` for the tool you are running in.
2. Read `<plugin root>/roles/architect.md` and `<plugin root>/guides/planning-lens.md`.

## Where this runs

- **Standalone (`/workflow:plan`)**: This session acts as the **architect** and talks to the human directly—no workflow manager in between. Spawn **council-arch** as a separate subagent (or external cross-family runner) exactly as `host.md` specifies, giving it `<plugin root>/roles/council-arch.md`, `<plugin root>/workflow.md`, `<plugin root>/guides/planning-lens.md`, and the run folder paths.
- **Inside Engineering**: The workflow manager starts `architect` and `council-arch` directly and keeps them alive for the whole run so later `PLAN PROBLEM:` and `Design` back-edges hit the same warm agents.

## 1. Set up the run folder

Ask the human for the run folder if they haven't given one, and confirm the source requirements (issue, notes, or existing `requirements.md`). Ensure `requirements.md` and `decisions.md` exist in the run folder.

If the run folder already has a human-approved `plan.md` and the human gives a `PLAN PROBLEM:`, `Design` finding, or change request, skip to **Amend mode** below.

## 2. Understand and restate the problem

Follow `<plugin root>/roles/architect.md` steps 1–2:
1. Research the codebase (standards, existing patterns, touched code and callers, local dependency/SDK versions).
2. Ask the human any clarifying, contradicting, or open questions. Wait for answers. **[HUMAN]**
3. Restate the understood problem statement and wait for the human to approve or correct it. **[HUMAN: approve or correct]**

## 3. Write and self-verify `plan.md`

Follow `<plugin root>/roles/architect.md` steps 3–4:
1. Write `plan.md` in the run folder against `<plugin root>/guides/planning-lens.md`.
2. Re-open the code and verify scope, gaps, callers, and locally checkable assumptions until nothing needs fixing.
3. Append any requirement, behaviour, scope, or contract decisions not in `requirements.md` to `decisions.md` under the Common instructions rules.

## 4. Council review loop (max 3 rounds)

Spawn (or resume) **council-arch** per `host.md` with:
- `<plugin root>/roles/council-arch.md`
- `<plugin root>/workflow.md`
- `<plugin root>/guides/planning-lens.md`
- The run folder paths: `requirements.md`, `plan.md`, `decisions.md`, and `plan-council.md` (from round 2 onward, so council-arch sees the prior verbatim record).

For each round (up to 3):
1. Council-arch returns findings and a verdict line (`VERDICT: APPROVED`, `VERDICT: CHANGES REQUESTED`, or `VERDICT: BLOCKED (...)`).
2. If `VERDICT: BLOCKED (...)`, stop and escalate the tool/environment failure to the human.
3. For each finding, accept it with a change to `plan.md`, or counter it with concrete evidence.
4. Append council-arch's **verbatim** review output and your **verbatim** reply for the round to `plan-council.md` (append-only, never summarize or paraphrase; `council-arch` stays read-only). Inside Engineering, the workflow manager writes this file; standalone, this session appends both verbatim and passes `plan-council.md` back to council-arch on the next round so nothing can be dropped or softened.
5. Send the reply and updated `plan.md` (plus `plan-council.md`) back to council-arch for the next round.
6. **Stop condition:**
   - Council returns `VERDICT: APPROVED`: handle any Low findings in the approving review (accept in `plan.md` or decline with `DECLINED LOW: <n> - <why>`), with no further council round.
   - After 3 rounds without approval: present the remaining open disputes to the human to decide. **[HUMAN]**

## 5. Walkthrough and approval

Follow `<plugin root>/roles/architect.md` step 5 (and `<plugin root>/skills/show-me/SKILL.md` by reading the file):
1. Walk the human through `plan.md`, including any Low findings fixed or declined and key tradeoffs.
2. Wait for the human to approve the plan. **[HUMAN: approve plan]**

Once approved, the run folder (`requirements.md`, `plan.md`, `decisions.md`, `plan-council.md`) is ready to hand off to `/workflow:engineering` (which can start directly at implementation, step 7) or to use standalone.

---

## Amend mode (changes after plan approval)

When invoked on an already-approved `plan.md` with a `PLAN PROBLEM:`, `Design` finding, or scope change:
1. Read `requirements.md`, `plan.md`, `decisions.md`, `plan-council.md` (if present), and the relevant code.
2. Evaluate the claim with evidence (follow `<plugin root>/roles/architect.md` steps 7–8) and classify the outcome with the required first-line marker:
   - `PLAN CHANGE:` → update `plan.md`, run council-arch, append council-arch's verbatim review and your reply to `plan-council.md`, then get human approval. **[HUMAN]**
   - `MINOR PLAN CHANGE:` → update `plan.md`, run council-arch (which verifies the minor label; if it returns `NOT MINOR`, escalate to `PLAN CHANGE:`), append the verbatim round to `plan-council.md`.
   - `NO PLAN CHANGE:` → explain why the plan stands with evidence.
