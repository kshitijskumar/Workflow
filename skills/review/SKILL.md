---
name: review
description: "Run the Review team as review manager: review a PR (yours or someone else's), a branch, or the changes since a fixed point, in rounds, on three separate axes: Correctness (bugs, edge cases, security, missing tests), Spec (does the change do what the issue/spec asked, no more and no less?) and Standards (does it follow this repo's documented standards plus a code-smell baseline?). Each axis runs in its own fresh sub-agent, every finding is checked against the real code, and a ledger tracks findings across rounds. Use when the human asks to review a PR, a branch, work-in-progress changes, or \"review since X\"."
---

# Review: three axes, then verified

You are the review manager. Read `roles/review-manager.md` in the plugin root (two folders up from this skill's folder) and follow it together with this procedure. Inside Engineering, the workflow manager starts you and gives you the run folder; standalone, the session that invoked this skill is the review manager.

Each axis (**Correctness**, **Spec**, **Standards**) runs in its own **fresh sub-agent** so reasoning doesn't leak across axes. Findings are then **verified** against the real code by a fresh verifier, and only survivors are reported — **side by side, never merged or reranked across axes**. If the user names a subset of axes, run only those and say which were skipped.

Sub-agent briefs live in `references/` next to this file. Pass their absolute paths to each sub-agent rather than pasting their contents.

---

## 1. Pin the fixed point and build the review packet

The fixed point is whatever the user said: a SHA, branch, tag, `main`, `HEAD~5`. If none was given, use the PR base or `origin/<default-branch>` when obvious (and say which), otherwise ask.

For a PR, check it out in its own worktree so the human's working copy stays untouched (works for forks too):

```bash
gh pr view <n> --json number,title,url,baseRefName,headRefName,author
git fetch origin <baseRefName>
git fetch origin pull/<n>/head
git worktree add --detach <review-folder>/worktree FETCH_HEAD
```

Run everything below inside that worktree with `origin/<baseRefName>` as the fixed point. On later rounds, fetch `pull/<n>/head` and `git -C <review-folder>/worktree checkout --detach FETCH_HEAD`. Remove the worktree when the human says the review is done.

Run these and **stop here on failure** (a bad ref or empty diff must not reach sub-agents):

```bash
git rev-parse --verify <fp>                     # ref resolves
git rev-parse HEAD                              # head SHA, the sub-agents' tools check
git diff --merge-base <fp> --stat               # what changed, and how much
git diff --merge-base <fp>                      # the diff
git ls-files --others --exclude-standard        # untracked files (read them in full: they have no diff)
git log --merge-base <fp>..HEAD --oneline 2>/dev/null || git log $(git merge-base <fp> HEAD)..HEAD --oneline
```

Write the result once as the **review packet** for every sub-agent:
- fixed point, resolved merge-base SHA, and head SHA;
- the commands above so the sub-agent can re-run them;
- local paths and resolved versions of dependencies/platform SDKs touched by the diff (from lockfile/build tool), or `none found`;
- `--stat` output, commit list, and untracked files marked "new, read in full".

Exclude generated and vendored files (lockfiles, `dist/`, snapshots, tool-generated migrations) from review, listing them in the packet as excluded.

## 2. Find the spec

Try in order and stop at the first hit:

1. Spec files given in your brief. In Engineering, `requirements.md` (including any linked rich references: HTML mockups, reference implementations, test suites/fixtures, or taste rubrics) plus `pr-body.md` (draft PR description — not spec, but its claims are checked against code).
2. A path, URL, or issue number the user gave.
3. For a PR: closing issues (`gh pr view <n> --json closingIssuesReferences`) and issue refs in commits/branch (`#123`, `Closes #45`, `PROJ-88`, `!67`), fetched with comments, plus the PR body (`gh pr view <n> --json body`).
4. The PR description alone — still run Spec, marking it `PR description only (weak)` in the report header.
5. A matching file under `docs/`, `specs/`, `rfcs/`, or `.scratch/`.
6. Ask the user. If there is none, **skip the Spec axis** and say so; Correctness still runs using commit messages as weak intent.

## 3. Find the standards

Collect documented standards (`CODING_STANDARDS.md`, `CONTRIBUTING.md`, `CLAUDE.md` / `AGENTS.md`, `docs/adr/*`, style guides) and lint/format configs so the Standards sub-agent knows **what tooling already enforces and therefore skips**.

## 4. Run the axis sub-agents in parallel

Issue all sub-agent calls in one message, in the foreground, each with a fresh context, one sub-agent per axis (no sharding) and **at most 10 findings per axis**. Pass the review packet plus the exact file paths below:

- **Correctness:** `references/tools-and-severity.md`, `references/reviewer-rules.md`, and `references/axis-correctness.md`.
- **Spec** (skip if no spec): `references/tools-and-severity.md`, `references/reviewer-rules.md`, `references/axis-spec.md`, and the spec path(s)/contents (plus `pr-body.md` if present).
- **Standards:** `references/tools-and-severity.md`, `references/reviewer-rules.md`, `references/axis-standards.md`, `references/smell-baseline.md`, the list of repo standards files, and the list of tool-enforced rules to skip.

## 5. Verify

Send **all** findings (tagged with their axis) to **one fresh verifier sub-agent** with the review packet and absolute paths to `references/tools-and-severity.md` and `references/verifier.md`. From round 2 on, also send every ledger finding marked as fixed since the last round with its fix commit.

Drop `REJECTED` findings and report the dropped count. Match survivors against the ledger (step 7): drop any finding that repeats one marked `declined` or `countered` unless the verifier shows the code still has a defect the reason didn't address. Never drop a Correctness finding solely because a decision-log entry countered it. Assign new ledger IDs to remaining findings.

## 6. Report

Read `references/report-format.md` and write `reviews/round-<n>.md` in the review folder following its exact shape and these rules:

- Within an axis, list findings worst first; omit empty severity groups. An axis with no findings says `"No findings"` plus one line on what was checked.
- Mark `PLAUSIBLE` findings and state what would confirm them.
- Verdict mapping per axis: ❌ for any Blocker, ⚠️ for any Major, ✅ otherwise. Never pick one winner across axes or write an overall score.
- **Stop condition:** `VERDICT: CLEAN` when no Blocker, Major, or `Design` finding is open (`open` or `reopened`) in the ledger across all rounds. Minors and Nits never block approval.
- **Tool failures:** if any reviewer or the verifier reports `TOOL FAILURE:`, or omits/mismatches `Tools check:` against the packet's head SHA, list what failed under `## Tool failures` and end with `VERDICT: BLOCKED (<short reason>)`. Never hide degraded tooling behind `VERDICT: CLEAN`.
- Keep the same fixed point on re-runs. Do not apply fixes. Never post to a PR unless the human asks (if asked, post inline comments prefixed with the ledger ID).

## 7. Ledger

`reviews/ledger.md` carries findings across rounds. Only the review manager writes it (at the start of each round with updates since the last round, and after verification):

```markdown
## Review ledger: <branch | PR #n> since <fp> (<merge-base sha>)
Spec: <source> · Standards: <files | baseline only>

| ID | Axis | Sev | Design | path:line | Title | Raised | Status | Closed | Note |
|---|---|---|---|---|---|---|---|---|---|
| R1-C1 | Correctness | Major | | src/a.kt:42 | Null id crashes save | r1 | fixed | r2 | 3f2a1c9, verified |
| R1-S2 | Spec | Minor | | ui/B.kt:10 | Unasked sort toggle | r1 | countered | r1 | Decision #4 |
| R2-T1 | Standards | Major | yes | data/Repo.kt:7 | Repo bypasses UseCase layer | r2 | open | | Sent to architect |
```

- **IDs** are `R<round>-<C|S|T><n>` (Correctness, Spec, Standards) and never change.
- **Status** is one of `open`, `fix claimed` (commit), `fixed` (verified), `reopened`, `declined` (reason), `countered` (decision-log entry). Verifier-rejected findings never enter the ledger.
- **Dispositions** come from `reviews/round-<n>-response.md` (`FIXED:` → `fix claimed`, `COUNTERED:` → `countered`, `DECLINED:` → `declined`, `DEVIATES FROM PLAN:` → architect decision) in Engineering, or from new commits and author PR thread replies (`gh api repos/{owner}/{repo}/pulls/<n>/comments`) standalone (a reply that rejects a finding with a reason marks it `declined`).
- The table is current state; history lives in the round reports, which are never overwritten.
