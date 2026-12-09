---
name: review
description: "Run the Review team as review manager: review a PR (yours or someone else's), a branch, or the changes since a fixed point, in rounds, on three separate axes: Correctness (bugs, edge cases, security, missing tests), Spec (does the change do what the issue/spec asked, no more and no less?) and Standards (does it follow this repo's documented standards plus a code-smell baseline?). Each axis runs in its own fresh sub-agent, every finding is checked against the real code, and a ledger tracks findings across rounds. Use when the human asks to review a PR, a branch, work-in-progress changes, or \"review since X\"."
---

# Review: three axes, then verified

You are the review manager. Read `roles/review-manager.md` in the plugin root (next to `workflow.md`, two folders up from this skill's folder) and follow it together with this procedure. Inside an Engineering run the workflow manager starts you as the review manager and gives you the run folder. Standalone, the session that invoked this skill is the review manager.

| Axis | Question | Typical failure it catches |
|---|---|---|
| **Correctness** | Does the code work? | Off-by-one, unhandled null, race, injection, swallowed error, untested branch |
| **Spec** | Does it do what was asked, no more and no less? | Missing requirement, scope creep, requirement done the wrong way |
| **Standards** | Is it written the way this repo writes code? | Broken convention, code smell |

The axes are independent: a change can pass any two and fail the third. Each runs in a **fresh sub-agent** so one axis's reasoning doesn't leak into another. Findings are then **verified** against the code, and only survivors are reported. Axes are reported **side by side, never merged or reranked across axes**. Ranking happens only inside an axis.

If the user names a subset ("just check the spec", "standards only"), run only those axes and say which were skipped.

---

## 1. Pin the fixed point and build the review packet

The fixed point is whatever the user said: a SHA, branch, tag, `main`, `HEAD~5`. If they gave none, use the PR base or `origin/<default-branch>` when it's obvious, and say which. Otherwise ask.

If the target is a PR, check it out in its own worktree so the human's working copy is untouched. This works for PRs from forks too:

```bash
gh pr view <n> --json number,title,url,baseRefName,headRefName,author
git fetch origin <baseRefName>
git fetch origin pull/<n>/head
git worktree add --detach <review-folder>/worktree FETCH_HEAD
```

Run everything below inside that worktree, with `origin/<baseRefName>` as the fixed point. On later rounds, run `git fetch origin pull/<n>/head` and `git -C <review-folder>/worktree checkout --detach FETCH_HEAD` before the commands below. Remove the worktree (`git worktree remove`) when the human says the review is done.

Run these and **stop here on failure**. A bad ref or empty diff must not reach the sub-agents.

```bash
git rev-parse --verify <fp>                     # ref resolves
git rev-parse HEAD                              # head SHA, the sub-agents' tools check
git diff --merge-base <fp> --stat               # what changed, and how much
git diff --merge-base <fp>                      # the diff
git ls-files --others --exclude-standard        # untracked files (read them in full: they have no diff)
git log --merge-base <fp>..HEAD --oneline 2>/dev/null || git log $(git merge-base <fp> HEAD)..HEAD --oneline
```

Write the result down once as the **review packet**. Every sub-agent receives it:

- the fixed point, resolved merge-base SHA and head SHA
- the commands above, so the sub-agent can re-run them
- where the resolved dependencies and platform SDKs live locally (e.g. `node_modules/`, the Gradle or Maven cache, `site-packages`, the platform SDK), with the resolved versions of those the diff touches, from the lockfile or build tool. Write `none found` if there are none.
- the `--stat` output and commit list
- the list of untracked files, marked "new, read in full"

Exclude generated and vendored files (lockfiles, `dist/`, snapshots, migrations produced by a tool) from review, but list them in the packet as excluded.

## 2. Find the spec

Try these in order and stop at the first hit:

1. The spec files your brief gives. In Engineering these are `requirements.md` and `decisions.md`, plus `pr-body.md`, the draft PR description: it is not spec, but its claims are checked against the code (see the Spec sub-agent). A `[confirmed by human]` requirement or scope entry in `decisions.md` counts as spec, so a deviation it records is not scope creep. An unconfirmed (`[proposed]`) entry does not suppress Spec or Standards findings, and no decision-log entry ever suppresses a Correctness defect — if a logged decision causes a bug or contradicts the requirements, report it so it can be challenged. Never read or ask for `plan.md`.
2. A path, URL, or issue number the user gave.
3. For a PR: the issues it closes (`gh pr view <n> --json closingIssuesReferences`) and issue references in commit messages or the branch name (`#123`, `Closes #45`, `PROJ-88`, GitLab `!67`). Fetch them with whatever the repo uses (`gh issue view`, `glab issue view`, a tracker MCP), including comments, because acceptance criteria often live there. Add the PR description (`gh pr view <n> --json body`) to whatever you find.
4. The PR description alone. If it is all you have, still run the Spec axis, and mark the spec as `PR description only (weak)` in the report header so a thin spec never looks like a pass.
5. A file under `docs/`, `specs/`, `rfcs/`, or `.scratch/` matching the branch or feature name.
6. Ask the user. If they say there is none, **skip the Spec axis** and say so in the report. Correctness still runs, using commit messages as weak intent.

## 3. Find the standards

Collect every file that documents how code is written here: `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `CLAUDE.md` / `AGENTS.md`, `docs/adr/*`, style guides, and lint/format configs. The configs are there so you know **what tooling already enforces, and therefore what to skip**.

On top of the repo's documents, the Standards axis always carries the **smell baseline** (Fowler, _Refactoring_ ch. 3). Three rules bind it:

- **The repo overrides.** A documented standard always wins. Where the repo endorses something the baseline would flag, drop the smell.
- **Always a judgement call.** A smell is a labelled heuristic ("possible Feature Envy"), never a hard violation, and is never ranked above Minor.
- **Only in new or changed code.** Don't flag a smell the diff merely touches. Flag it only if the diff introduces or worsens it.

Each entry reads _what it is_ → _how to fix_:

- **Mysterious Name**: a name that doesn't reveal what it does or holds. → Rename it. If no honest name comes, the design is murky.
- **Duplicated Code**: the same logic shape in more than one hunk or file, or one that copies existing code the author could have called. → Extract it, or call the existing one.
- **Feature Envy**: a function that uses another object's data more than its own. → Move it onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together. → Bundle them into one type.
- **Primitive Obsession**: a raw string or number standing in for a domain concept. → Give the concept its own small type.
- **Repeated Switches**: the same `switch` or `if`-cascade on the same discriminator in several places. → Use polymorphism, or one shared map.
- **Shotgun Surgery**: one logical change forces scattered edits across many files. → Gather what changes together into one module.
- **Divergent Change**: one module is edited for several unrelated reasons. → Split it so each module changes for one reason.
- **Speculative Generality**: abstraction, params, or hooks for needs the spec doesn't have. → Inline it until a real need appears.
- **Message Chains**: `a.b().c().d()` navigation the caller shouldn't depend on. → Hide the walk behind one method.
- **Middle Man**: a unit that mostly just delegates. → Cut it and call the target directly.
- **Refused Bequest**: a subtype that ignores or overrides most of what it inherits. → Use composition instead of inheritance.

## 4. Run the axis sub-agents in parallel

Issue all sub-agent calls in one message, in the foreground, each with a fresh context.

One sub-agent per axis, no sharding: each reviewer sees the whole change, so problems that span files stay visible.

**At most 10 findings per axis per run.** This review is meant to run in rounds, like peer review: fix what was reported, run it again, and stop when every axis passes (step 6). The cap keeps each round short and focused on what matters most. Anything left over comes up in a later round.

### Rules every sub-agent gets (paste verbatim)

> - Read the **full file** around every hunk, plus the direct callers and callees of changed functions. Never judge from the diff alone. Untracked files have no diff: read them whole.
> - Only report problems **introduced or made worse by this diff**. If you notice a pre-existing issue, put it under "Pre-existing (FYI)" and keep it to one line.
> - Every finding needs:
>   - `path:line` (line in the new version)
>   - a severity: **Blocker**, **Major**, **Minor**, or **Nit**
>   - a one-sentence claim
>   - the **evidence**: the quoted code, plus the rule, spec line, or concrete failing input
>   - a fix in one or two lines
> - Tag a finding `Design` when fixing it would change the approach or structure, not just a few lines.
> - If you can't name concrete evidence, it is not a finding. Leave it out.
> - Skip anything a linter, formatter, or type checker in this repo already enforces.
> - Review every changed file **before** choosing what to report. Then report at most **10 findings, the most severe first**.
> - **Tools check**: start your reply with `Tools check: <output of git rev-parse HEAD> · <output of ls on one dependency path from the packet>`, run yourself.
> - **No silent degradation**: if commands or tools you need fail (e.g. shell/sandbox errors, missing git history, unreadable dependency caches), do not silently fall back and return "No findings". Report `TOOL FAILURE: <what failed and what you could not check>` at the top of your reply, in place of the tools check if that failed.

**Severity scale (shared by all axes):**

| Severity | Meaning |
|---|---|
| **Blocker** | Wrong results, data loss, security hole, crash on a realistic path, or a core spec requirement missing |
| **Major** | Likely bug on an edge path, partial requirement, missing test for new logic, hard violation of a documented standard |
| **Minor** | Robustness gap, unclear code, smell, small scope creep |
| **Nit** | Optional polish. Only report a Nit if there's room after more severe findings. |

### Correctness sub-agent

Give it the packet, the rules, and this brief:

> Find defects this change introduces. Work through:
>
> 1. **Logic**: conditions, off-by-one, wrong operator or variable, inverted checks, unreachable or dead branches.
> 2. **Inputs and edges**: null or empty values, zero, negatives, unicode, very large inputs, and duplicate or concurrent calls.
> 3. **Errors**: swallowed exceptions, missing cleanup or `finally`, partial writes, and retries that aren't idempotent.
> 4. **State and concurrency**: races, shared mutable state, ordering assumptions, and stale caches.
> 5. **Contracts**: changed signatures, return shapes, or defaults whose callers weren't updated. Grep for callers.
> 6. **Framework and dependency behaviour**: when code adds, uses in a new way, configures or replaces a framework, library or platform piece (a component, base class, wrapper or config), disables a framework lifecycle hook, or relies on implicit library defaults (e.g. ORM/query defaults, HTTP client retries or timeouts, middleware ordering, inherited theme/style attributes, composition locals, dialog/window defaults), verify the actual behaviour against the locally installed dependency or SDK (source, bytecode, schema/resource definitions) rather than assuming from memory.
> 7. **Security**: injection (SQL, shell, path, template), authn/authz checks, secrets in code or logs, unsafe deserialization, and SSRF.
> 8. **Resources and performance**: leaks, N+1 queries, unbounded loops or allocations, and blocking calls on hot paths.
> 9. **Tests**: is each new branch or behaviour exercised? Do the tests assert outcomes, not just that the code ran? Is a deleted or weakened test justified?
>
> For each bug, give the concrete input or sequence that triggers it.

### Spec sub-agent (skipped if there is no spec)

Give it the packet, the rules, the spec contents or path, and this brief:

> First list the spec's requirements as numbered, checkable items, including acceptance criteria from issue comments. Then report:
>
> - **(a)** requirements missing or partial;
> - **(b)** behaviour the spec didn't ask for (scope creep);
> - **(c)** requirements that look implemented but are implemented wrongly.
>
> If the brief includes a draft PR description, also report each claim in it that the code or repo contradicts: a summary item, follow-up list or disclosed behaviour change that doesn't match the code, or a verification or CI claim for a check that didn't run or a workflow that doesn't exist.
>
> Don't report missing or weak tests; the Correctness axis covers them. Quote the spec line for each finding. End with a coverage table: `requirement → done / partial / missing`.

### Standards sub-agent

Give it the packet, the rules, the list of standards files, the list of tool-enforced rules to skip, and the **smell baseline from step 3 pasted in full**. The sub-agent has no other access to it. Brief:

> Report:
>
> - **(a)** every breach of a documented standard, citing the file and the rule. These may be Major.
> - **(b)** baseline smells the diff introduces, labelled "possible <Smell>". These are Minor at most, and suppressed where a repo standard endorses the pattern.

## 5. Verify

Agents over-report, so nothing reaches the user unchecked. Send **all** findings, tagged with their axis, to **one fresh verifier sub-agent** together with the packet and the **Tools check** and **No silent degradation** rules from step 4.

The verifier's brief:

> For each finding, open the cited code and decide:
>
> - **CONFIRMED**: you can see the defect or breach, and the evidence holds.
> - **PLAUSIBLE**: it is likely real, but it depends on something you can't see (runtime config, an external service). Say what would settle it.
> - **REJECTED**: the code doesn't say that, the case is already handled elsewhere, the finding is pre-existing, or tooling enforces it. Give the reason in one line.
>
> You may lower a severity. Raise one only with new evidence. Merge exact duplicates **within** an axis. Do not move findings between axes and do not rank across axes.
> For claims about dependency, framework or platform behaviour, check the locally installed package or SDK (source, bytecode, definitions) before deciding; do not rely on memory or mark locally checkable behaviour `PLAUSIBLE`.
> Only reject a Spec or Standards finding based on `decisions.md` when the entry is `[confirmed by human]` and directly covers the point; never reject a Correctness defect solely because an entry appears in `decisions.md`.

From round 2 on, also send the verifier every ledger finding marked as fixed since the last round, with its fix commit. Its brief for those:

> For each, open the code at the current head and decide **FIXED** (the defect is gone and the fix introduces no new one) or **REOPENED** (it is still there; say where).

Drop REJECTED findings. Report how many were dropped, so the user can see the noise rate.

Then match the survivors against the ledger (step 7). Drop a finding that repeats one marked `declined`, or `countered` by a `[confirmed by human]` decision-log entry, unless the verifier shows the code still has the defect the reason didn't address. Never drop a Correctness finding only because a decision-log entry countered it. Give every remaining finding a new ledger ID.

## 6. Report

Write the report to `reviews/round-<n>.md` in the review folder, in this exact shape:

```markdown
# Review: <branch | PR #n> since <fp> (<merge-base short SHA>)
<N files, +A/−D lines> · Round <n> · Spec: <source | PR description only (weak) | none> · Standards: <files | baseline only>

## Ledger since last round
Fixed: R1-C1, R1-S3 · Reopened: R1-C2 · Declined: R1-T4 · Still open: …   (omit in round 1)

## Correctness
### Blocker
- **R2-C1** `src/auth/session.ts:88`: Expired tokens pass validation: `exp` is compared in ms against a value in s. Input: token with exp = now+1s. **Fix:** multiply `exp` by 1000. [CONFIRMED]
- **R2-C2** [Design] …
### Major
…

## Spec
<coverage table>
### Blocker / Major / Minor …

## Standards
### Major / Minor / Nit …

## Pre-existing (FYI)
- … (one line each, optional)

---
**Summary:** Correctness: <n> (worst: <one line>) · Spec: <n> (worst: …) · Standards: <n> (worst: …) · <k> findings dropped in verification.
**Verdict per axis:** Correctness ✅/⚠️/❌ · Spec ✅/⚠️/❌/skipped · Standards ✅/⚠️/❌
VERDICT: CLEAN | VERDICT: FINDINGS (<n> Blocker, <n> Major, <n> Minor, <n> Nit; <n> Design) | VERDICT: BLOCKED (<reason>)
```

Report rules:

- Within an axis, list findings worst first. An empty severity group is omitted. An axis with no findings says "No findings" plus one line on what was checked. Silence isn't a pass.
- Mark PLAUSIBLE findings and state what would confirm them.
- The verdict mapping is: ❌ for any Blocker, ⚠️ for any Major, ✅ otherwise.
- Never pick one winner across axes, and never write an overall score. The reader decides which axis matters for this merge.
- **Stop condition for the rounds:** the change is ready to approve when no Blocker, Major or `Design` finding is open in the ledger. That is `VERDICT: CLEAN`. Minors and Nits never block approval. The counts in the verdict line are the ledger's open findings (`open` or `reopened`) across all rounds, after this round's verification.
- **Tool failures:** if any axis reviewer or the verifier reports `TOOL FAILURE:` for checks that could not run, or its reply has no `Tools check:` line or one whose SHA differs from the packet's head SHA, list what failed and what could not be verified under a `## Tool failures` section and end with `VERDICT: BLOCKED (<short reason>)` instead of `VERDICT: CLEAN`. Never hide degraded tooling behind a clean verdict.
- On a re-run, keep the same fixed point.
- Do not apply fixes. If the user wants fixes, they'll ask, and the finding list is the work order.
- Never post to the PR unless the human asks. When asked, post each finding as an inline comment that starts with its ledger ID.

## 7. Ledger

`reviews/ledger.md` in the review folder carries findings across rounds. Only the review manager writes it. Update it after every round, and at the start of a round with what happened since the last one.

```markdown
## Review ledger: <branch | PR #n> since <fp> (<merge-base sha>)
Spec: <source> · Standards: <files | baseline only>

| ID | Axis | Sev | Design | path:line | Title | Raised | Status | Closed | Note |
|---|---|---|---|---|---|---|---|---|---|
| R1-C1 | Correctness | Major | | src/a.kt:42 | Null id crashes save | r1 | fixed | r2 | 3f2a1c9, verified |
| R1-S2 | Spec | Minor | | ui/B.kt:10 | Unasked sort toggle | r1 | declined | r1 | Decision #4 |
| R2-T1 | Standards | Major | yes | data/Repo.kt:7 | Repo bypasses UseCase layer | r2 | open | | Sent to architect |
```

- **IDs** are `R<round>-<C|S|T><n>` (Correctness, Spec, Standards) and never change. Everyone refers to findings by ID.
- **Status** is one of `open`, `fix claimed` (commit), `fixed` (verified by the verifier), `reopened`, `declined` (reason), `countered` (decision-log entry). Verifier-rejected findings never enter the ledger; the round report only counts them.
- **Where dispositions come from:**
  - In Engineering, from `reviews/round-<n>-response.md`: lines `FIXED: <ID> - <sha>`, `DECLINED: <ID> - <why>`, `DEVIATES FROM PLAN: <ID> - <why>`, and the architect's decisions on those.
  - Standalone, from new commits on the branch or PR and from the author's replies in PR review threads (`gh api repos/{owner}/{repo}/pulls/<n>/comments`). A reply that rejects a finding with a reason marks it `declined`.
- The table is current state. History lives in the round reports, which are never overwritten.

## Why three axes, and why verify

- Code can follow every standard and implement the wrong thing (Spec fails).
- Code can do exactly what the issue asked and break conventions (Standards fails).
- Code can do both and still crash on an empty list (Correctness fails).

Reporting the axes separately stops a clean pass on one from masking a failure on another.

Verification exists because a review's value is mostly its precision: one false Blocker costs more trust than three missed Nits. Showing the dropped count keeps the filter honest.
