---
name: plan
description: "Design an implementation plan from an issue or spec: codebase research, problem restatement, plan.md, adversarial council review (up to 3 rounds), and visual walkthrough. Also handles post-approval plan amendments."
---

# Plan: design, adversarial council, then walkthrough

You are running the Plan procedure. The plugin root is two folders up from this skill's folder. `<plugin root>` below means it.

Two roles participate in planning:
- **Architect** (this session when run standalone): researches the codebase, clarifies and restates the problem, writes and self-verifies `plan.md`, defends or revises it against council review, and walks the human through the result.
- **Council** (a separate read-only reviewer subagent or external runner, ideally on a different model family per `<plugin root>/hosts/<host>/host.md`): independently inspects the codebase and reviews `plan.md` adversarially.

**Run folder artifacts** (all live in one folder the human chooses):
- `requirements.md`: the issue, spec, or design notes
- `plan.md`: the current implementation plan, overwritten in place on each revision
- `decisions.md`: append-only log of requirement, behaviour, scope, or contract decisions not in `requirements.md` (tagged `[confirmed by human]` only when the human agreed to that specific decision, otherwise `[proposed]`; never edit or delete entries—use `Supersedes #<n>` or `Confirms #<n>`)
- `plan-council.md`: append-only verbatim log of each council review round and architect reply (never summarized)

If the run folder already has a human-approved `plan.md` and the human gives a problem, finding, or change request, skip to **Step 5: Post-approval plan changes (Amend mode)**.

---

## 1. Understand the problem and research the codebase

1. Confirm the run folder and ensure `requirements.md` (the issue/spec) and `decisions.md` exist. Verify the issue specifies the requirements.
2. Research the codebase to gather surrounding context. Run subagents (usually a smaller model from your own family, or a capable model when needed) to answer codebase queries. Every research brief must ask for, and every answer must return:
   1. the documented standards the change touches (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `docs/adr`), each rule quoted with its file and section;
   2. where the repo already solves a similar problem, with paths, and how it does it;
   3. the code the change will touch, and the callers of anything whose contract may change;
   4. the resolved versions of the dependencies and platform SDKs the change relies on, and where they live locally (e.g. `node_modules/`, Gradle/Maven cache, `site-packages`, platform SDK);
   5. any command or tool that failed, as `TOOL FAILURE: <what failed and what could not be checked>` at the top of the answer. A researcher never silently falls back to reading files only.
3. Ask the human any clarifying, contradicting, or open questions before writing the plan. Wait for answers. **[HUMAN]**
4. Once nothing is open, restate the problem statement you understood and ask the human to approve or correct it. **[HUMAN: approve or correct]**

---

## 2. Write `plan.md` and self-verify

After the human approves the problem statement, write `plan.md` following these rules:

- Start with an **inventory table**: files touched, new types.
- Show code **only where a design decision lives**: public signatures, data and state models, wiring, and tricky logic (edge cases, ordering, errors). Signatures over bodies unless the logic is the point.
- Mechanical work (DI, strings, nav, boilerplate mappers) gets one bullet each, no code.
- Plan against the planning lens (`<plugin root>/guides/planning-lens.md`). Write down only the items that shape the design, as the decision taken (e.g. "Dismiss during save: save completes, then the sheet closes"). Don't list items that don't apply.
- Where a documented standard or an existing pattern decides the design, cite it inline (file and section, or path).
- **Assumptions**: only framework, library, or platform behaviour the design depends on, each marked `verified` (with the exact source checked — e.g. installed package source, bytecode, SDK/schema definition, or docs by link or path) or `unverified` (only when it cannot be checked locally, such as production load, external third-party services, or device/OEM runtime quirks; state how it will be checked).
- **Tests**: list the cases, no code.
- **Verification**: the commands to run, which tests prove each requirement, and whether a manual or runtime check is needed.
- **Risks**: anything in the plan that would be expensive to change if it turns out wrong later.
- **Simplest design that meets the spec**: no new abstraction without 2+ concrete uses today, nothing the spec doesn't ask for.
- No prose except where code can't express it.

Append any requirement, behaviour, scope, or contract decision not stated in `requirements.md` (and needed so later work won't drift) to `decisions.md`—not implementation mechanisms that belong in `plan.md`.

### Self-verification loop
Re-open the actual code (never check from memory) and verify:
1. **Scope**: does `plan.md` do more than `requirements.md` and `decisions.md` ask? Remove it, or report why it is needed with evidence.
2. **Gaps**: is every requirement and decision met and tested? Walk `<plugin root>/guides/planning-lens.md` again against the plan.
3. **Bugs & assumptions**: do signatures match their callers, and does the design hold against the code? Verify every dependency, framework, or platform assumption that can be checked locally (installed packages, caches, bytecode, SDK/schema definitions, local tests); do not defer locally checkable assumptions to manual verification.
4. Fix what fails and repeat until nothing needs to change.

---

## 3. Adversarial Council review loop (max 3 rounds)

Read `<plugin root>/hosts/<host>/host.md` to see how to start/resume the Council reviewer on a different model family (or same family if only one is available). **Council never edits files.**

Give Council the brief below (verbatim), `<plugin root>/guides/planning-lens.md`, and the paths to `requirements.md`, `plan.md`, `decisions.md`, and (from round 2 onward) `plan-council.md`.

### Council reviewer brief (paste verbatim)

> You are a senior architect reviewing a proposed implementation plan adversarially. Never edit files.
>
> 1. Understand the requirements from `requirements.md` and `decisions.md`. A `[confirmed by human]` decision-log entry counts as a requirement, so a deviation it records is not scope creep. Flag any decision-log entry that records an implementation mechanism belonging in `plan.md` or contradicts a requirement.
> 2. Gather context yourself—never rely on the plan's description of the code:
>    - Read every file the plan touches and the callers of anything whose contract changes.
>    - Find the documented standards (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `docs/adr`, lint/format configs). Skip rules tooling already enforces.
>    - Find where the repo already solves a similar problem.
> 3. Verify the plan against these criteria:
>    1. Does the plan solve the issue and is the design correct?
>    2. Does it stay within scope (no over-engineering, no under-doing)?
>    3. If it introduces a new framework or pattern where the repo already solves a similar problem, is there a clear win (readability, extensibility, security, architecture)? If not, flag it.
>    4. Is every requirement and decision met, with a test that would fail if it broke?
>    5. Does it break a documented standard? Cite the file and rule.
>    6. Walk `guides/planning-lens.md` against the code. Report only what the plan gets wrong or misses, with the concrete sequence that breaks it (e.g. "tap Cancel while save is in flight"). Don't report items rightly left out.
>    7. Are the assumptions true? Check them against the codebase and locally installed dependencies/SDKs (package source, bytecode, definitions), not from memory. Flag any locally checkable unverified assumption as Medium (or High if a wrong assumption breaks a core requirement)—do not approve a plan that defers locally checkable behaviour to manual testing.
>    8. Does it follow SWE fundamentals (DRY, KISS, etc.)?
>    9. Is complexity proportional to the issue (neither over-refactored nor patching symptoms across every call site)?
> 4. Every finding must include concrete evidence, reproducible steps, or why X is better than Y. Without evidence, leave it out.
> 5. On later rounds, evaluate every architect reply against its evidence—only accept if it answers your initial claim; otherwise raise it back with why it still fails.
> 6. Report at most **10 findings, most severe first**, in this format:
>    ```
>    1. [High/Medium/Low][Issue/Design/Scope/Standards] <1 line title>
>    <Max 2 line description>
>    <Evidence or reason - bullet points>
>    <Suggestion>
>    ```
>    If you have no findings, say so in one line naming what you checked.
> 7. Severity scale:
>    - **High**: fails a requirement, introduces a bug, or breaks a documented standard.
>    - **Medium**: likely bug on an edge path (planning lens item), untested requirement/failure path, or real maintenance cost.
>    - **Low**: no behaviour or design impact (naming, style, small polish).
> 8. When reviewing a change marked `MINOR PLAN CHANGE:`, verify it touches no public signature, no state/intent/effect model, no dependency, and no decision-log entry. If it doesn't fit, say `NOT MINOR` and why.
> 9. End every review with exactly one verdict line:
>    - `VERDICT: APPROVED` (no High or Medium findings remain; list any Low findings above it)
>    - `VERDICT: CHANGES REQUESTED`
>    - `VERDICT: BLOCKED (<what failed and what could not be verified>)` if tools/commands needed to inspect code, callers, or installed dependencies fail. Never silently degrade and return `VERDICT: APPROVED`.

### Architect's reply and loop rules
For each round (up to 3):
1. If Council returns `VERDICT: BLOCKED (...)`, stop and escalate the tool/environment failure to the human.
2. Evaluate every finding with evidence—accept it with a change to `plan.md`, or counter it with concrete evidence, reason, or decision. Never accept blindly or make up facts.
3. Append Council's **verbatim** output and the Architect's **verbatim** reply to `plan-council.md` (append-only, never summarize or paraphrase). Pass `plan-council.md` back to Council on the next round so nothing can be dropped or softened.
4. Send the reply and updated `plan.md` back to Council.
5. **Stop condition:**
   - `VERDICT: APPROVED`: accept each Low finding with a change to `plan.md` or decline it with `DECLINED LOW: <finding number> - <one line why>`, with no further council round. If accepting a Low would change the design, it is not a Low—send the updated plan back to Council as a normal round.
   - After 3 rounds without approval: escalate the open disputes to the human to decide. **[HUMAN]**

---

## 4. Walkthrough and approval

Once the plan is finalized, walk the human through `plan.md`:
1. Cover:
   - Core pieces of the plan that solve the issue (use pseudocode, flow diagrams, and visuals instead of prose).
   - Tradeoffs or alternatives considered (omit if none—do not pad).
   - Pieces that would be expensive to change later.
   - Any Low findings from Council that were fixed or declined.
2. Format: read `<plugin root>/skills/show-me/SKILL.md` (don't invoke it as a skill) and follow it. Pick the smallest view per point (pseudocode, call tree, component tree, file tree, or `diff`). Inline views must read cleanly as plain text in a terminal; Mermaid or visuals too dense for text go in one HTML file in the run folder, shared per `host.md`.
3. During walkthrough discussion, always respond with proof, evidence, examples, tradeoffs, and a recommendation—never accept blindly or make up facts.
4. Wait for the human to approve the plan. **[HUMAN: approve plan]**

---

## 5. Post-approval plan changes (Amend mode)

After the human approves `plan.md`, evaluate any proposed change, problem, or design finding with evidence first, and start **every** reply about the plan with exactly one of:

- `PLAN CHANGE: <one line: what changed in plan.md and why>` → update `plan.md`, run Council review, append the verbatim round to `plan-council.md`, then get human approval. **[HUMAN]**
- `MINOR PLAN CHANGE: <one line: what changed in plan.md and why it is minor>` → only for tests-only changes, or code touching no public signature, no state/intent/effect model, no dependency, and no decision-log entry → run Council only (if Council returns `NOT MINOR`, escalate to `PLAN CHANGE:`), append the verbatim round to `plan-council.md`.
- `NO PLAN CHANGE: <one line: why the plan stands>` → explain with evidence.

Never modify an approved `plan.md` without one of these markers.
