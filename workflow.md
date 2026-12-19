## Workflow
This file defines workflows. Each one is a set of steps, and each step is run by a role.
When asked to use a workflow, follow its steps unless the human explicitly asks to skip one.
The steps are a minimum for process: an agent may do extra checks or lookups if that solves the problem better, but never adds scope beyond what its role file allows (e.g. the developer's approved plan ceiling).
The human may not name a step, or may name it loosely. If a step clearly fits the request, use it.

### Hosts
A host is the tool the workflows run in, such as Claude Code or Antigravity. Each host has a folder `hosts/<host>/`, next to this file, with a `host.md` that says how to start and message role agents, which model each role uses, and how to share HTML with the human. Read the `host.md` for the tool you are running in. Nothing outside `hosts/` depends on a particular host.

### Roles
Role files live in `roles/`, next to this file.

#### Common instructions applicable to all

##### Decision log
1. Each run keeps an append-only `decisions.md` (never edit or delete an entry; any agent may propose or challenge one). Add an entry only if all three hold:
   1. It is a requirement, behaviour, scope or contract decision (e.g. an edge-case rule agreed with the human, a deliberate scope boundary, a backwards-compatibility tradeoff) — not an implementation mechanism that belongs in `plan.md` (e.g. a specific library call, hook, lifecycle flag, retry wrapper or internal token/field mapping).
   2. It is not stated in the requirements.
   3. A later step would go off track or misunderstand something without it.
2. Schema:
```
## <Problem name> decision log
<3-4 line summary of the original problem>

### <n>. <Step> - <role> - round <r> [<status>]
<1-2 lines: the decision, how it was reached, and the context at the time>
[<link>]
```
   - `status`: `confirmed by human` (only when the human agreed to that specific decision — approving the plan does not confirm log entries) | `proposed`.
   - `link` (optional): `Confirms #<m>` (when the human later confirms a `proposed` entry) | `Supersedes #<m>` (to challenge/replace an entry, with reason).

##### Run folder and tool failures
3. Every run keeps its files in one folder: `<workflow-runs-dir>/<run-slug>/`
   - `requirements.md`: the issue, notes, docs, and links/paths to rich references (HTML mockups/artifacts, reference code to port or match, test suites/fixtures, or taste rubrics) given at the start
   - `plan.md`: the architect's current plan, overwritten in place on each revision
   - `decisions.md`: the decision log
   - `pr-body.md`: the draft PR description, kept by the developer
   - `reviews/round-<n>.md`: the output of each review round
   - `reviews/round-<n>-response.md`: the developer's disposition of each finding in that round
   - `reviews/ledger.md`: every review finding and its current status, kept by the review manager
   - `pr-map.html`: interactive PR mental-model walkthrough generated at the ship gate (or on demand) for non-trivial diffs
   - `blackbox.md`: optional post-run audit written by Blackbox after session close or PR merge

   Agents read these files directly. They are not relayed through the manager.
   An agent reads only the files its step gives it.
   These files are not committed unless the human asks.
4. In workflows with a workflow manager, each role runs as its own agent and gets only what its step names (see `roles/workflow-manager.md`).
5. **No silent tool degradation:** if a required command or tool fails (shell/sandbox error, missing git history, unreadable dependency cache), report `TOOL FAILURE: <what failed and what could not be checked>` at the top of the reply (and `VERDICT: BLOCKED (<reason>)` for verdict-emitting roles). Never silently degrade to a clean or approved verdict.

### Discovery
Refers to the workflow of turning an idea into an issue ready for Engineering.
1. Thought-partner (optional): explore the problem and possible approaches with the human.
2. Product-owner: grilling session, scope check, then the issue is filed with the human's approval.
3. The filed issue is the input to step 1 of Engineering.

Discovery runs without a workflow manager. Each role runs directly in the session the human talks to.
Start a fresh session for product-owner and give it only thought-partner's conclusion, so the grilling isn't anchored on the earlier discussion.
The handoff to Engineering is the filed issue.

Thought-partner can also be used on its own, outside any workflow.

### Engineering
Refers to the workflow of picking an issue to getting the PR merged.

Model tiers (unless asked otherwise). The host's `host.md` maps each tier to a model.
| Role | Tier | Effort |
|---|---|---|
| Workflow manager | the session's model | - |
| Architect | most capable | Medium |
| Council-arch | most capable, from a different model family than the architect | Medium |
| Developer | mid-tier | Medium |
| Review manager | most capable | Medium |
| Review axes and verifier | most capable | Medium |

The architect and council-arch use different model families so their blind spots don't overlap. If only one family is available, both use it.

#### Steps
1. The architect gets the requirements. Any question, concern or confirmation request it raises goes to the human. [HUMAN]
2. The architect restates the problem it understood. [HUMAN: approve or correct]
3. The architect writes `plan.md`. Council-arch gets the requirements, the plan and the decision log.
4. Plan review loop. One round is one council review plus the architect's reply.
   1. Council findings go to the architect word for word.
   2. The architect accepts each finding with a plan change, or counters it with evidence. The reply and the updated plan go back to council.
   3. The loop ends when council returns `APPROVED`, or after 3 rounds. Low findings in the approving review go to the architect to fix or decline, with no further council round.
   4. If council has not approved after 3 rounds, the open points go to the human to decide. [HUMAN]
5. The architect walks the human through the plan, including the Low findings it fixed and declined. [HUMAN: approve plan]
6. After the human approves the plan, any change to it (from any source) goes back through the architect. The architect marks every reply about the plan with one of:
   1. `PLAN CHANGE:` → council, then the human. [HUMAN]
   2. `MINOR PLAN CHANGE:` → council only. Minor means a change that touches no public signature, no state/intent/effect model, no dependency and no decision-log entry—for example, tests, mechanical wiring (DI bindings, imports, strings/resources, boilerplate mappers), private/internal refactors within a module, or defensive guards (null/empty/cancellation checks) that preserve the agreed UX and state model. If council disagrees with the label, it becomes a `PLAN CHANGE:`. The human sees minor changes at the ship gate (step 9.1).
   3. `NO PLAN CHANGE:` → continue.
7. The developer implements the plan on a feature branch, reports what it verified, and drafts `pr-body.md`.
8. Review loop. One round is one Review-team round (see Review) plus the fixes for that round.
   1. The developer commits the implementation. The review manager gets the requirements, `pr-body.md`, the branch and its base. It never gets the plan or the decision log, so the review isn't anchored to them.
   2. The review manager runs the round and returns `reviews/round-<n>.md` and a verdict line.
   3. Findings go to the developer by ledger ID. Any finding tagged `Design`, or one the developer says would deviate from the plan, goes to the architect first. The architect decides fix or counter. If a finding is already covered by a decision in `decisions.md`, the developer or architect triages and counters/declines it by citing the decision-log entry. If a fix changes the plan, step 6 applies.
   4. The developer fixes the accepted findings, one commit per fix, records each finding's outcome in `reviews/round-<n>-response.md`, and updates `pr-body.md` to match.
   5. The loop ends at `VERDICT: CLEAN`: no open Blocker, Major or Design finding. The developer then fixes or declines the open Minor and Nit findings, with no further review round.
   6. After 5 rounds, stop and ask the human whether to run more. [HUMAN]
9. Ship.
   1. Before asking to push, for non-trivial diffs, a fresh read-only subagent runs `skills/pr-map/SKILL.md` on the branch against its base (with `pr-body.md` and the active `host.md`, never the developer, and never `plan.md` or `decisions.md` so the walkthrough stays unanchored to the plan and reflects ground-truth code reality; running `skills/pr-map/scripts/validate.py` is allowed) and writes `pr-map.html` in the run folder. Show the human `pr-map.html` (shared per `host.md`), the branch, the commit list, the minor plan changes, and the Minor and Nit review findings fixed (with commits) and declined (with reasons). The human may also ask for a `pr-map` at any point during the run.
   2. Alongside step 9.1 (before pushing), the architect lists every `unverified` assumption and every Risk in `plan.md`, each with how it was checked or `not checked`. Show the list to the human. If the human skips a check, the developer adds the item to `pr-body.md` as known-unverified. [HUMAN: approve push]
   3. Push and open a PR with `pr-body.md` as its description. When later commits change it, the developer updates `pr-body.md` and the PR description together.
   4. Wait for CI (if configured). Failures go to the developer. Review the fix according to what it changed: lint/format/CI-config only needs no review once CI passes; test-only fixes get a verifier check on the CI fix commit(s) (via the review manager) to confirm assertions weren't weakened or bypassed; production-code fixes get one Review-team round.
   5. Agents never merge. Hand the PR to the human for peer review and merge. [HUMAN]
10. Every Engineering participant except the Review team may read the decision log and append to it under the rules in Common instructions. Nobody edits an existing entry.

#### Teams within workflow
1. Coordination
   1. Workflow manager
2. Planning and decision
   1. Architect
   2. Council-arch
3. Development
   1. Developer
4. Review (see Review)
   1. Review manager
   2. Correctness, Spec and Standards reviewers, and the verifier

### Review
Refers to the workflow of reviewing a change in rounds until no Blocker, Major or Design finding is open. It runs inside Engineering (step 8) or on its own for any PR, branch or ref, including someone else's PR with only its description as the spec.

The procedure is `skills/review/SKILL.md`. Standalone, start it with `/workflow:review <PR#|branch|ref>`.

#### Team
1. Review manager: follows the procedure, keeps the ledger, and reports one verdict per round. Kept for the whole run, like the architect; see `roles/review-manager.md` for role boundaries.
2. Correctness, Spec and Standards reviewers, and the verifier: fresh sub-agents the review manager starts every round. The axis reviewers never see the ledger.

#### Steps for one round
1. Pin the fixed point (round 1 only), build the review packet, and find the spec and standards.
2. Record what happened since the last round in the ledger.
3. Run the three axis reviewers in parallel, at most 10 findings each.
4. One verifier checks every finding against the code, and confirms or reopens the fixes claimed since the last round.
5. Match survivors against the ledger, give them IDs, write `reviews/round-<n>.md`, update `reviews/ledger.md`, and end with the verdict line.

#### Where it runs
- In Engineering: the workflow manager starts the review manager once and resumes it each round. The review folder is the run folder. Findings go to the developer and the architect by ID, through the workflow manager.
- Standalone: the session that ran `/workflow:review` is the review manager and talks to the human directly. The review folder is `<review-runs-dir>/<slug>/`. A later `/workflow:review` on the same target continues from its ledger. Nothing is posted to the PR unless the human asks.

### Blackbox
Refers to the optional post-run audit of a completed Engineering run (after PR merge or session close) to surface stage escapes, shared blind spots at `[HUMAN]` gates, and trust signals for making the workflow more self-sufficient over time.

Start it in a fresh session with `/workflow:blackbox <run-folder> [PR#]`. It runs without a workflow manager and talks to the human directly.

#### Steps
1. Brief human check-in: ask if any approved gate turned out to be a misinterpretation later, whether external feedback or chat-only friction occurred, and whether any step felt unnecessary.
2. Read the run folder (`requirements.md`, `plan.md`, `decisions.md`, `reviews/`), PR/CI history (if provided), and sibling `<workflow-runs-dir>/*/blackbox.md` files (if any).
3. Audit stage escapes, classify each `[HUMAN]` gate (`CLEAN`, `CAUGHT`, `SHARED MISS`, or `POST-GATE ESCAPE`), and prefer deterministic guardrails over prompt additions.
4. Write `<run-folder>/blackbox.md` (0-3 evidence-backed learnings, or `NO SYSTEMIC LEARNINGS`). Blackbox never edits application code or workflow files itself.
