---
name: code-review
description: "Review the changes since a fixed point (commit, branch, tag, or merge-base) on three separate axes: Correctness (bugs, edge cases, security, missing tests), Spec (does the change do what the issue/spec asked, no more and no less?) and Standards (does it follow this repo's documented standards plus a code-smell baseline?). Each axis runs in its own fresh sub-agent, then every finding is checked against the real code before it is reported. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to \"review since X\"."
---

# Code review: three axes, then verified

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

Run these and **stop here on failure**. A bad ref or empty diff must not reach the sub-agents.

```bash
git rev-parse --verify <fp>                     # ref resolves
git diff --merge-base <fp> --stat               # what changed, and how much
git diff --merge-base <fp>                      # the diff
git ls-files --others --exclude-standard        # untracked files (read them in full: they have no diff)
git log --merge-base <fp>..HEAD --oneline 2>/dev/null || git log $(git merge-base <fp> HEAD)..HEAD --oneline
```

Write the result down once as the **review packet**. Every sub-agent receives it:

- the fixed point and resolved merge-base SHA
- the commands above, so the sub-agent can re-run them
- the `--stat` output and commit list
- the list of untracked files, marked "new, read in full"

Exclude generated and vendored files (lockfiles, `dist/`, snapshots, migrations produced by a tool) from review, but list them in the packet as excluded.

## 2. Find the spec

Try these in order and stop at the first hit:

1. A path, URL, or issue number the user gave.
2. Issue references in commit messages or the branch name (`#123`, `Closes #45`, `PROJ-88`, GitLab `!67`). Fetch them with whatever the repo uses (`gh issue view`, `glab issue view`, a tracker MCP), including comments, because acceptance criteria often live there.
3. The PR description (`gh pr view --json body`).
4. A file under `docs/`, `specs/`, `rfcs/`, or `.scratch/` matching the branch or feature name.
5. Ask the user. If they say there is none, **skip the Spec axis** and say so in the report. Correctness still runs, using commit messages as weak intent.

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
> - If you can't name concrete evidence, it is not a finding. Leave it out.
> - Skip anything a linter, formatter, or type checker in this repo already enforces.
> - Review every changed file **before** choosing what to report. Then report at most **10 findings, the most severe first**.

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
> 6. **Security**: injection (SQL, shell, path, template), authn/authz checks, secrets in code or logs, unsafe deserialization, and SSRF.
> 7. **Resources and performance**: leaks, N+1 queries, unbounded loops or allocations, and blocking calls on hot paths.
> 8. **Tests**: is each new branch or behaviour exercised? Do the tests assert outcomes, not just that the code ran? Is a deleted or weakened test justified?
>
> For each bug, give the concrete input or sequence that triggers it.

### Spec sub-agent (skipped if there is no spec)

Give it the packet, the rules, the spec contents or path, and this brief:

> First list the spec's requirements as numbered, checkable items, including acceptance criteria from issue comments. Then report:
>
> - **(a)** requirements missing or partial;
> - **(b)** behaviour the spec didn't ask for (scope creep);
> - **(c)** requirements that look implemented but are implemented wrongly;
> - **(d)** requirements with no test that would fail if they broke.
>
> Quote the spec line for each finding. End with a coverage table: `requirement → done / partial / missing / untested`.

### Standards sub-agent

Give it the packet, the rules, the list of standards files, the list of tool-enforced rules to skip, and the **smell baseline from step 3 pasted in full**. The sub-agent has no other access to it. Brief:

> Report:
>
> - **(a)** every breach of a documented standard, citing the file and the rule. These may be Major.
> - **(b)** baseline smells the diff introduces, labelled "possible <Smell>". These are Minor at most, and suppressed where a repo standard endorses the pattern.

## 5. Verify

Agents over-report, so nothing reaches the user unchecked. Send **all** findings, tagged with their axis, to **one fresh verifier sub-agent** together with the packet.

The verifier's brief:

> For each finding, open the cited code and decide:
>
> - **CONFIRMED**: you can see the defect or breach, and the evidence holds.
> - **PLAUSIBLE**: it is likely real, but it depends on something you can't see (runtime config, an external service). Say what would settle it.
> - **REJECTED**: the code doesn't say that, the case is already handled elsewhere, the finding is pre-existing, or tooling enforces it. Give the reason in one line.
>
> You may lower a severity. Raise one only with new evidence. Merge exact duplicates **within** an axis. Do not move findings between axes and do not rank across axes.

Drop REJECTED findings. Report how many were dropped, so the user can see the noise rate.

## 6. Report

Use this exact shape:

```markdown
# Review: <branch> since <fp> (<merge-base short SHA>)
<N files, +A/−D lines> · Round <n> · Spec: <source | none> · Standards: <files | baseline only>

## Correctness
### Blocker
- `src/auth/session.ts:88`: Expired tokens pass validation: `exp` is compared in ms against a value in s. Input: token with exp = now+1s. **Fix:** multiply `exp` by 1000. [CONFIRMED]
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
```

Report rules:

- Within an axis, list findings worst first. An empty severity group is omitted. An axis with no findings says "No findings" plus one line on what was checked. Silence isn't a pass.
- Mark PLAUSIBLE findings and state what would confirm them.
- The verdict mapping is: ❌ for any Blocker, ⚠️ for any Major, ✅ otherwise.
- Never pick one winner across axes, and never write an overall score. The reader decides which axis matters for this merge.
- **Stop condition for the rounds:** the change is ready to approve when no axis is ❌ or ⚠️ and the reviewers found no Blocker or Major. Minors and Nits never block approval.
- On a re-run, keep the same fixed point. Don't re-raise a finding the author rejected with a reason in a commit message or PR reply, unless the code still shows the defect.
- Do not apply fixes. If the user wants fixes, they'll ask, and the finding list is the work order.

## Why three axes, and why verify

- Code can follow every standard and implement the wrong thing (Spec fails).
- Code can do exactly what the issue asked and break conventions (Standards fails).
- Code can do both and still crash on an empty list (Correctness fails).

Reporting the axes separately stops a clean pass on one from masking a failure on another.

Verification exists because a review's value is mostly its precision: one false Blocker costs more trust than three missed Nits. Showing the dropped count keeps the filter honest.
