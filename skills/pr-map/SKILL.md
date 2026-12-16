---
name: pr-map
description: Turn a PR, branch, or diff into a visual mental-model walkthrough — a self-contained interactive HTML flow diagram grouped by behavioral slices with click-to-inspect diff snippets, plus an ultra-brief chat handoff for on-demand deep dives. Use standalone on any PR/diff, or at the Engineering ship gate.
---

# PR Map: visual mental model of a diff

Build a fast, accurate mental model of what a PR or diff actually does and how it works, so the human can grasp the structure first and deep-dive only where needed.

The plugin root is two folders up from this skill's folder. Read `hosts/<host>/host.md` in the plugin root for how to share HTML with the human.

---

## 1. Resolve the target and read the real diff

Accept whatever target the human (or workflow manager) gives: a PR number/URL, a branch, a ref/range (`base..head`), or the uncommitted working tree. If none was given, use the current branch against `origin/<default-branch>` when obvious (and say which), otherwise ask.

Gather the real diff before designing any diagram:
- For a PR: `gh pr view <n> --json number,title,body,baseRefName,headRefName,files` and `gh pr diff <n>`.
- For a branch/range: `git diff --merge-base <base> --stat` and `git diff --merge-base <base>` (plus `git ls-files --others --exclude-standard` for untracked files).
- **Ground strictly in the actual diff and surrounding code**, never solely in the PR description or `plan.md`. If a required git/gh command fails, report `TOOL FAILURE: <what failed>` and stop.
- Exclude generated and vendored noise (lockfiles, `dist/`, snapshots, build artifacts) from diagrams, noting them briefly if relevant.

**Size-adapt:**
- **Trivial diff** (< ~50 non-test lines, docs/config-only, or a single localized tweak): skip HTML and reply with a 3–5 line inline summary of what changed and why.
- **Non-trivial diff**: build the interactive HTML walkthrough below.

---

## 2. Slice by behavioral flow, not file tree

Group production changes into **2–5 behavioral slices** (e.g., entry/UI → state/logic → persistence → side effects). Never mirror the directory tree.

- Collapse tests, mocks, fixtures, docs, and mechanical wiring into one final compact **Tests & Wiring** slice (table view) so core runtime behavior stands out.
- Cap each diagram at **~8–12 nodes**; split into another slice if denser.
- Pick the diagram shape that fits each slice:
  - Branching, pipelines, parsers → **Flowchart**
  - Cross-component / async / lifecycle handoffs → **Sequence or lane flow**
  - UI or entity lifecycles → **State transition flow**
  - Structural refactors → **Before → After boundary flow**

---

## 3. Build the self-contained HTML walkthrough

Read `references/template.html` next to this file and use it as the structural, CSS, and JS skeleton (inline SVG, no external CDN dependencies, so it renders offline and on headless machines):
- **Inside Engineering:** save to `<run-folder>/pr-map.html`.
- **Standalone:** save to a clean path in the run/scratch/workspace-appropriate output location (never commit it unless asked).

Required structure:
1. **Header:** PR/branch title, diff stats (`+add / -del`, prod vs. test file counts), and a 1-sentence TL;DR.
2. **Dual navigation:**
   - Top **tab bar** (`0. Overview`, `1..N` behavioral slices, final `Tests & Wiring`) for random access.
   - **`← Prev / Next →` stepper** with `Step X of Y` so the human can also walk through linearly.
3. **Mandatory diff-status legend & node styling:**
   - **Added** (green), **Modified** (amber), **Removed / Dropped** (red dashed), **Existing Context** (slate).
   - Every diagram must clearly distinguish *what changed* from unchanged surrounding context.
4. **View 0 — Overview:**
   - One high-level end-to-end flow diagram (≤ 10 nodes) showing the whole PR's shape.
   - A short callout box for any **notable side effect, behavior change, or non-obvious architectural choice** (and inside Engineering, any notable drift from `plan.md` if provided).
   - Clickable slice cards that jump directly to each slice tab.
5. **Views 1..N — Behavioral Slices + Click-to-Inspect Panel:**
   - Left: focused inline SVG diagram with clickable nodes (`file:symbol` subtitles, clear edge labels).
   - Right: sticky **Node Inspector** panel. Clicking any node shows:
     - Exact `file:line` anchor
     - 1–2 line *what/why* summary + brief edge-case bullets
     - **Key diff snippet (4–15 lines, `+`/`-` highlighted)** for **load-bearing logic** (state transitions, guards, SQL queries, parser branches, concurrency/lifecycle hooks, error handling) so the human sees *how* it works. Skip snippets for pure UI-layout boilerplate, imports, or mechanical wiring.
6. **Final View — Tests & Wiring:**
   - Compact table summarizing test coverage, fixtures, docs, and mechanical wiring.

---

## 4. Chat handoff (keep it ultra-brief)

When `pr-map.html` is generated, **do not duplicate the diagrams or slice summaries as a wall of text in chat.** Output only:
1. A 1–2 line TL;DR (plus 1 line for any critical side-effect callout, if applicable).
2. The HTML artifact path/link, shared per `hosts/<host>/host.md`.
3. A 1-line invitation to deep-dive (e.g., *"Open to browse, or ask me to zoom into any slice, node, or diff hunk."*).

---

## 5. On-demand deep-dive

- **Standalone:** Answer follow-up questions in chat (e.g. *"zoom into slice 2"*, *"show the full diff for node X"*, *"what happens on error in Y?"*) directly from the real code/diff with focused hunks and `file:line` links.
- **Inside Engineering:** The `pr-map` subagent is one-shot. All follow-up questions from the human route through the workflow manager per `roles/workflow-manager.md`—to the **Developer** for implementation/code ("how") questions, the **Architect** for design/plan ("why" or change) questions, and the **Review manager** for review questions.
