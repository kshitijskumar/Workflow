# workflow

A Claude Code and Antigravity plugin that takes work from a rough idea to a merged pull request through a fixed sequence of role-based AI agents, with the human approving every decision that matters.

## What it is

Three workflows, defined in [workflow.md](workflow.md):

- **Discovery**: idea → filed GitHub issue. A *thought-partner* helps you explore the problem, then a *product-owner* grills you on requirements, checks scope, and files the issue once you approve it.
- **Engineering**: issue → PR ready for merge. A *workflow manager* coordinates separate agents:
  - **Architect** restates the problem, writes the plan, and defends it.
  - **Council-arch** reviews the plan adversarially, on a different model family so its blind spots don't match the architect's.
  - **Developer** implements the approved plan exactly: nothing more, nothing less.
  - The **Review team** reviews each round of the code (see Review below).
- **Review**: change → reviewed in rounds until nothing blocking is left. Engineering uses it for its review loop, and you can run it on its own for any PR, including someone else's with only its description. A *review manager* stays the same agent for the whole run, keeps a ledger of every finding across rounds, and never sees the plan. Each round it starts fresh sub-agents for three separate axes (Correctness, Spec, Standards), and then one verifier that checks every finding against the code.

Each role gets only the files its step needs. Decisions not covered by the requirements go into an append-only decision log, so later steps don't drift.

## How to use it

Install the plugin in Claude Code:

```
/plugin marketplace add kshitijskumar/workflow
/plugin install workflow@workflow
```

Or in the Antigravity CLI, to run everything on Gemini:

```
agy plugin install https://github.com/kshitijskumar/Workflow
agy --model gemini-4-neon-medium
```

Every role then runs on the session's model, because Antigravity can't pin a subagent to a model. See "Hosts" in [workflow.md](workflow.md) for the other differences.

Then start a workflow from a session:

| Goal | Command |
|---|---|
| Think through a problem | `/workflow:thought-partner` |
| Turn an idea into an issue | `/workflow:product-owner` (start it in a fresh session with the thought-partner's conclusion) |
| Take an issue to a PR | `/workflow:engineering`, then give it the issue and a run folder |
| Review a PR, branch or ref | `/workflow:review <PR#|branch|ref>`; run it again on the same target for the next round |
| Get a visual explanation | `/workflow:show-me` |

The product-owner role needs the `grilling` and `to-spec` skills installed. It will not fetch them for you.

## What to expect

**You will be asked to decide at these points (Engineering):**

1. Answer the architect's questions and approve its restatement of the problem.
2. Settle any plan disputes still open after 3 council rounds.
3. Approve the plan after the architect walks you through it.
4. Approve any substantive plan change made after that.
5. Approve the push. You'll see the branch, commits, minor plan changes, and the Minor and Nit review findings that were fixed or declined.
6. Review and merge the PR yourself. **Agents never merge.**

**Loops have limits:** plan review stops after 3 council rounds and code review asks you before going past 5 rounds. Code review ends once no Blocker, Major or Design finding is open in the ledger.

**Run artifacts** live in a run folder you choose (`requirements.md`, `plan.md`, `decisions.md`, `reviews/round-<n>.md`, `reviews/ledger.md`). They aren't committed unless you ask.

**Default models:** in Claude Code, Opus for architect and the Review team, Sonnet for developer, a GPT model for council-arch (falling back to Claude if unavailable). You can override them per run. In Antigravity, every role uses the session's Gemini model.

## Repo layout

```
workflow.md          workflow definitions and shared rules
roles/               one instruction file per role
agents/              agent definitions for the Engineering and Review roles (Antigravity uses their body as the role brief)
skills/              entry-point skills that start each workflow
guides/              shared guides roles read, such as the planning lens
.claude-plugin/      Claude Code plugin and marketplace manifests
.antigravity-plugin/ Antigravity plugin manifest
```
