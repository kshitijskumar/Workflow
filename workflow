## Workflow
This document specifies rules different steps for the workflow. When asked to use a specific workflow, it should find the workflow rules
and then the agents should follow the instructions. Each workflow specifies the instructions that an agent must follow unless asked explicitly to skip that step, but the
agent should not be limited to the said instructions and can do more if that solves the problem at hand.
Workflow step might not be always asked explicitly or with correct name, but if workflow.md file is asked to be used and a certain step seems relevant to request, then it should be used

### Roles
Team roles exists at - /roles

#### Common instructions applicable to all
1. During the workflow run there should be a running md file in place where the session decision lives, how that works
   1. Is something discussed or told mentioned anywhere in the requirements given? -> if not, that becomes a candidate to go in the decisions file
   2. Is the decision candidate relevant such a way that if next step does not know this they might go off track or misunderstand something? -> if yes, go in the decision file
2. Not everything is supposed to go in the decision file, if conditions satisfies for this, then only they should go there
3. What point to be checked or considered for decision file is upto the agent, if agent thinks this should be part of the decision file, it checks the above conditions on it, if it satisfies, then add in the file
4. If a decision file exists, then append on it, but if it does not then create one yourself, naming is upto you, the name can be derived from the problem statement or requirements file, and should live in the project modules relevant for this
5. Every agent going over the decisions should know, this is not carved in stone, agents are allowed to raise concerns, challenge any decision previously taken if it diverts from the goal, contradicts something else
6. Decision file should look something like this
```
## <Problem name> decisions logs
<3-4lines summary of the original problem statement>

### 1. <Workflow step that added this section>
1. <1-2 lines max specifying concisely what the decision is, how it came to be and what its surrounding context was at the time>
```
7. every workflow should be run by a separate agent who is provided what is required to them, decisions are provided to all of them

### Engineering
Refers to the workflow of picking an issue to getting the PR merged.
Each role in the workflow is a subagent of its own, and in that session same subagent should be continued
Default models for each role unless asked to use another
1. Workflow manager - The agent responsible for spawning subagents and ensuring the workflow from one step to another and the mediator between the agents and the human
2. Architect - opus 5.5 Medium/gpt 6.2 sol Medium
3. Council-arch - opus 5.5 Medium/gpt 6.2 sol Medium
4. Developer - sonnet 5.5 High/gpt 6.1 terra High

#### Steps and guidelines for the workflow
1. First the issue goes to the Architect along with any additional docs, notes provided by the user or issue
   1. If Architect raises any question/concern or asks for confirmation or anything, that should be asked to the user
2. Once the Architect creates the plan, the resources given to architect (issue, notes etc) and the plan should be sent to Council-arch
3. Plan review loop
   1. If council-arch raises any points - that should be sent to Architect
   2. Architect response and the updated plan should be sent back to council-arch for review
   3. This review-fix loop should run for max 3 rounds or when coucil-arch approves the plan - whichever comes first
   4. If the loop ends and council is still not satisfied - those points come to the user to decide
4. When the plan is approved, ask the architect to walkthrough the plan to user
5. Whenever at any point a claim supposed to change the plan - then architect and council should consult with eachother before accepting the plan change else respond back
6. Once the plan is approved by user, the plan goes to the developer for the implementation
7. Once the developer confirms that the changes are done, the changes are committed and review agent(s) should spawn with the requirements and asked to review the changes
8. Each fix gets its own commit for easier tracking.
9. If a review finding by anyone supposed to change the implementation from plan or change the design itself, then that finding first goes to the architect and depending the result the fix/counter should be done
10. Once the review loops finds no more high/medium severity bugs or design related findings, or any low nit findings that does not add much value then it should stop and update the user
11. If the review loops crosses the limit of 5, workflow manager should stop and tell the user and ask whether it is allowed to run another loop or not
12. All the participants of this workflow are allowed to refer/append/edit the decision logs 

#### Teams within workflow
1. Planning and decision
   1. Architect
   2. Council arch
2. Development
   1. Developer
   2. Reviewer
