# workflow

A Claude Code plugin that takes work from a rough idea to a merged pull request through a fixed sequence of role-based AI agents, with the human approving every decision that matters.

## What it is

Two workflows, defined in [workflow.md](workflow.md):

- **Discovery**: idea → filed GitHub issue. A *thought-partner* helps you explore the problem, then a *product-owner* grills you on requirements, checks scope, and files the issue once you approve it.
- **Engineering**: issue → PR ready for merge. A *workflow manager* coordinates separate agents:
  - **Architect** restates the problem, writes the plan, and defends it.
  - **Council-arch** reviews the plan adversarially, on a different model family so its blind spots don't match the architect's.
  - **Developer** implements the approved plan exactly: nothing more, nothing less.
  - **Reviewer** is a fresh agent every round. It reviews the diff against the requirements and never sees the plan.

Each role gets only the files its step needs. Decisions not covered by the requirements go into an append-only decision log, so later steps don't drift.

## How to use it

Install the plugin in Claude Code:

```
/plugin marketplace add kshitijskumar/workflow
/plugin install workflow@workflow
```

Then start a workflow from a session:

| Goal | Command |
|---|---|
| Think through a problem | `/workflow:thought-partner` |
| Turn an idea into an issue | `/workflow:product-owner` (start it in a fresh session with the thought-partner's conclusion) |
| Take an issue to a PR | `/workflow:engineering`, then give it the issue and a run folder |
| Get a visual explanation | `/workflow:show-me` |

The product-owner role needs the `grilling` and `to-spec` skills installed. It will not fetch them for you.

## What to expect

**You will be asked to decide at these points (Engineering):**

1. Answer the architect's questions and approve its restatement of the problem.
2. Settle any plan disputes still open after 3 council rounds.
3. Approve the plan after the architect walks you through it.
4. Approve any substantive plan change made after that.
5. Approve the push. You'll see the branch, commits, minor plan changes, and the Low findings that were fixed or declined.
6. Review and merge the PR yourself. **Agents never merge.**

**Loops have limits:** plan review stops after 3 council rounds and code review asks you before going past 5 rounds. A review round ends the loop once it finds no High, Medium or Design issues.

**Run artifacts** live in a run folder you choose (`requirements.md`, `plan.md`, `decisions.md`, `reviews/round-<n>.md`). They aren't committed unless you ask.

**Default models:** Opus for architect and reviewer, Sonnet for developer, a GPT model for council-arch (falling back to Claude if unavailable). You can override them per run.

## Repo layout

```
workflow.md          workflow definitions and shared rules
roles/               one instruction file per role
agents/              Claude Code agent definitions for the Engineering roles
skills/              entry-point skills that start each workflow
.claude-plugin/      plugin and marketplace manifests
```
