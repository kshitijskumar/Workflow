## Workflow
This file defines workflows. Each one is a set of steps, and each step is run by a role.
When asked to use a workflow, follow its steps unless the human explicitly asks to skip one.
The steps are a minimum: an agent may do more if that solves the problem better.
The human may not name a step, or may name it loosely. If a step clearly fits the request, use it.

### Roles
Role files live in `roles/`, next to this file.

#### Common instructions applicable to all
1. Each run keeps a decision log (see the run folder). An item goes in it only if both are true:
   1. It is not stated in the requirements.
   2. A later step would go off track or misunderstand something without it.
   Any agent can propose an item. It must pass both checks to be added.
2. The log is append-only. Never edit or delete an entry. To challenge a decision, add a new entry that says `Supersedes #<n>` and gives the reason.
3. Any agent may challenge a decision that drifts from the goal or contradicts something else. Decisions are not carved in stone.
4. Format:
```
## <Problem name> decision log
<3-4 line summary of the original problem>

### <n>. <Step> - <role> - round <r>
<1-2 lines: the decision, how it was reached, and the context at the time>
[Supersedes #<m>]
```
5. Every run keeps its files in one folder: `<workflow-runs-dir>/<run-slug>/`
   - `requirements.md`: the issue, notes and docs given at the start
   - `plan.md`: the architect's current plan, overwritten in place on each revision
   - `decisions.md`: the decision log
   - `reviews/round-<n>.md`: the output of each review round

   Agents read these files directly. They are not relayed through the manager.
   An agent reads only the files its step gives it.
   These files are not committed unless the human asks.
6. In workflows with a workflow manager, each role runs as its own agent and gets only what it needs: its role file, the run folder paths for its step, and the decision log.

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

Default models (unless asked otherwise):
| Role | Model | Effort |
|---|---|---|
| Workflow manager | the session's model | - |
| Architect | opus 5.5 | Medium |
| Council-arch | gpt 6.2 sol | Medium |
| Developer | sonnet 5.5 | Medium |
| Reviewer | opus 5.5 | Medium |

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
   2. `MINOR PLAN CHANGE:` → council only. Minor means tests only, or code that touches no public signature, no state/intent/effect model, no dependency and no decision-log entry. If council disagrees with the label, it becomes a `PLAN CHANGE:`. The human sees minor changes at the ship gate (step 9.1).
   3. `NO PLAN CHANGE:` → continue.
7. The developer implements the plan on a feature branch and reports what it verified.
8. Review loop. One round is one fresh reviewer plus the fixes for that round.
   1. The developer commits the implementation. A fresh reviewer gets the requirements, the decision log and the diff. The reviewer never gets the plan, so it reviews with fresh context instead of being anchored to it.
   2. Findings go to the developer. Any finding tagged `Design`, or one the developer says would deviate from the plan, goes to the architect first. The architect decides fix or counter. If the fix changes the plan, step 6 applies.
   3. The developer fixes the accepted findings, one commit per fix.
   4. The loop ends when a round has no High, Medium or Design findings. The developer then fixes or declines that round's Low findings, with no further review round.
   5. After 5 rounds, stop and ask the human whether to run more. [HUMAN]
9. Ship.
   1. Show the human the branch, the commit list, the minor plan changes, and the Low findings fixed (with commits) and declined (with reasons). [HUMAN: approve push]
   2. Push and open a PR. The PR description comes from the requirements and the plan.
   3. Wait for CI. Failures go to the developer, and fixes get one review round.
   4. Agents never merge. Hand the PR to the human for peer review and merge. [HUMAN]
10. Every participant may read the decision log and append to it under the rules in Common instructions. Nobody edits an existing entry.

#### Teams within workflow
1. Coordination
   1. Workflow manager
2. Planning and decision
   1. Architect
   2. Council-arch
3. Development
   1. Developer
   2. Reviewer
