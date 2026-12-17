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
- Cap each diagram at **~8–12 nodes** and **at most 5 columns** (Overview: flowchart-only, ≤ 10 nodes, ≤ 5 columns).
- **Above 5 columns (or > 12 nodes):**
  - Split **only at a natural boundary** (never mid-step). Label the tabs `2a. …` / `2b. …` (sequential `data-view` indices), end part `a` with an unnumbered `"continues in 2b →"` node (`n-cont`, `data-goto="<view>"`), and begin part `b` with an unnumbered `"from 2a"` node (`n-cont`, `data-goto="<view>"`) that carries part `b`'s only `START` pill and feeds into step `1`. Numbering restarts at `1` in each part.
  - If there is **no natural boundary**, do not split or squeeze: keep all columns in one diagram and let `.flow-wrap` scroll sideways.
- Pick the diagram shape that fits each slice:
  - Branching, pipelines, parsers → **Flowchart** (phase columns, left → right)
  - Cross-component / async / lifecycle handoffs → **Sequence or lane flow** (lanes as columns, time top → bottom)
  - UI or entity lifecycles → **State transition flow** (phase columns, left → right)
  - Structural refactors → **Before → After boundary flow** (phase columns, left → right)

---

## 3. Layout, routing, and reading-order rules

Every diagram (Overview included) is **written as static inline SVG markup** directly in the HTML so diagrams render even when script is disabled or stripped. Script only adds interaction (tabs, guided walk, inspector). Without script, all views stack visibly and static `"or"` markers still appear; generated step headings appear during the interactive walk.

### A. Phase-column grid (Flowchart, State-transition, Before → After, Overview)
- **Reading direction:** strictly left to right across named phase columns (`.colh`, e.g. `Entry → Validate → Decide → Effects`).
- **Fixed geometry & coordinates:** node rect `190×58` (`rx="8"`), column gap `90` (pitch `280`), row gap `42` (pitch `100`), left/right margin `24`. Reserve an empty top (and/or bottom) lane row whenever any long edge or back-edge exists.
  - Column `c` (`0`-indexed): `x = 24 + 280c`; `viewBox` width `= 280·cols − 42` (e.g. `1078` for 4 cols).
  - Row `r` (`0`-indexed): `y = top + 100r`; horizontal edge `y = row y + 29`; `viewBox` height `= bottom of last row + 24`.
  - Without a top lane: `top = 70`, column headers at `y = top − 42` (`28`).
  - With a top lane: `top = 170`, column headers at `y = top − 92` (`78`), lane at `y = top − 71` (`99`), `.laneh` caption at `y = top − 50` (`120`, clear of vertical lane risers).
  - Badge circle at `(x, y)`, `r="11"`; `START` pill at `(x + 16, y − 24)`, `58×18`; `or` pill `32×20` centred on `x + 95` in the row gap.
  - Label baseline `7px` above a horizontal segment, or at `x + 8` beside a vertical segment.
  - **Node text limits:** titles ≤ ~22 chars, subtitles ≤ ~26 chars; if longer, shorten to `File.kt:symbol`.
- **Draw order & arrowheads:** draw **edges first, then nodes, then edge labels**. Give every `<svg>` its own prefixed `<defs>` (`v0-a`, `v1-a`, …) with `refX="10"` so arrow tips land flush on node borders. Top/bottom lane entries connect at node horizontal centre (`x + 95`) to stay clear of the top-left badge.
- **Overlap-prevention routing rules:**
  1. **Neighbouring-only direct edges:** direct right-angle (`H`/`V`) connectors join only neighbouring columns (`c → c+1`) or neighbouring rows in the same column, bending only at the column-gap midpoint.
  2. **Lane rows for long edges & back-edges:** any edge skipping ≥ 1 column, and any right-to-left back-edge (retries/loops), must route through an empty reserved lane row. A top lane may only enter/exit row-1 nodes; a bottom lane may only enter/exit the last row (so a drop never cuts through an intermediate node). Two edges in the same lane must not have overlapping horizontal spans — use top lane, then bottom lane, then add another lane row.
  3. **No crossed pairs:** never draw `A1→B2` together with `A2→B1` (they collide on the vertical segment at the gap midpoint); reorder rows instead. Fan-out from one source sharing a trunk is fine.
  4. **Label budgets & halos:** straight-edge labels ≤ ~12 chars; bent-edge labels ≤ ~7 chars (45px post-bend stretch); lane-row labels: any length that fits inside the edge's horizontal span with ~10px to spare; same-column labels beside the vertical segment. If a label is longer, move it into the target node's subtitle. Every edge label uses `.lbl` (background halo via `stroke: var(--surface)`).

### B. Sequence / lane diagrams
- Lanes are columns with `.colh` participant headers and vertical dashed `.lifeline` lines (`x + 95`); time runs top to bottom. Use the same `190×58` boxes and `280`/`100` column/row spacing.
- Model each step as an **activation box** (`.node`) on its lane's lifeline, with **one box per time row**.
- Messages (`.e`) leave the source box at the bottom, run down its lifeline, and go horizontally into the side of the target box. Horizontal segments may cross lifelines, never boxes or labels. Centre each message label inside its horizontal span, in a stretch between two lifelines, with ~10px to spare.
- Shared steps (`all` / `one-of`) use consecutive time rows. For `one-of`, place `<g class="or" data-step="N">` in the vertical gap between them — it may sit on a lifeline, never on a message segment (if centred would land on a message segment, shift to the nearest clear spot in that gap).

### C. Reading order & shared-step classification
- **One `START` marker** per diagram (Overview included): a `.start` pill above step 1 (step 1 must be `single`), or above `"from Na"` in a continued slice.
- **Numbered steps:** sequential `1..M` with no gaps along the reading direction. Nest `<g class="badge">` inside its `<g class="node">` (after `<rect>`).
- **Unnumbered nodes:** context (`n-ctx`), removed (`n-rem`), and continuation (`n-cont`) nodes have no `data-step` and no badge.
- **Classify shared steps as data (template owns the wording):** never hand-write `"each of these happens"` or `"one of these runs"` prose in the SVG or inspector. Set attributes on every numbered `.node`:
  - `data-step="<N>"` and `data-kind="single" | "all" | "one-of"`.
  - **`all`:** each of these happens, and their order doesn't matter (they may run one after another, together, or at unrelated times). **If order matters between nodes, give them separate step numbers** rather than a shared `all` step.
  - **`one-of`:** exactly one branch runs. Put the **same** `data-cond="<short condition>"` (e.g. `coupon valid / invalid`) on every node in the step, draw the static `<g class="or" data-step="N">` pill between the branches, and show each branch's condition on its incoming edge label (or target subtitle if too long).
- **Edges & labels:** every `.e` and `.lbl` carries `data-from="<source-id>"` and `data-to="<target-id>"`. Every `.node` carries a page-unique `data-id="<id>"`.

---

## 4. Build the self-contained HTML walkthrough

Read `references/template.html` next to this file — it is both the structural/CSS/JS skeleton and the runnable worked example (inline SVG, zero external dependencies). Copy its structure, CSS, and JS verbatim, and **replace all example content** (header, tabs, SVGs, `details`, Tests & Wiring table):
- **Inside Engineering:** save to `<run-folder>/pr-map.html`.
- **Standalone:** save to a clean path in the run/scratch/workspace-appropriate output location (never commit it unless asked).

Required structure:
1. **Header:** PR/branch title, diff stats (`+add / -del`, prod vs. test file counts), and a 1-sentence TL;DR.
2. **Dual navigation:**
   - Top **tab bar** (`0. Overview`, `1..N` behavioral slices, final `Tests & Wiring`) for random access.
   - **`← Prev / Next →` view stepper** with `View X of Y` so the human can also move across tabs linearly.
3. **Mandatory diff-status legend & node styling:**
   - Keep the 4-item legend unchanged: **Added** (green, `n-add`), **Modified** (amber, `n-mod`), **Removed / Dropped** (red dashed, `n-rem`), **Existing Context** (slate, `n-ctx`).
   - Every diagram must clearly distinguish *what changed* from unchanged surrounding context. (When a slice is split at a natural boundary, style its `"continues in Nb →"` / `"from Na"` nodes with `n-cont` and `data-goto` — do not add a fifth legend swatch.)
4. **View 0 — Overview:**
   - One high-level end-to-end flowchart (≤ 10 nodes, ≤ 5 columns) with `START`, numbered steps, `.walk-controls` ("Walk this slice"), and sticky `.inspector`.
   - A short callout box for any **notable side effect, behavior change, or non-obvious architectural choice** (and inside Engineering, any notable drift from `plan.md` if provided).
   - Clickable slice cards that jump directly to each slice tab.
5. **Views 1..N — Behavioral Slices + Guided Walk + Click-to-Inspect Panel:**
   - Left: `.walk-controls` (`▶ Walk this slice`, `← Prev`, `Next →`, `Step X of M`) above `.flow-wrap` containing `<svg class="diagram" viewBox="0 0 W H" style="--w:Wpx">` with clickable `.node` boxes (`file:symbol` subtitles, haloed edge labels).
   - Right: sticky `.inspector` panel (`aria-live="polite"`). Clicking any node (or stepping through a walk) shows:
     - Exact `file:line` anchor
     - 1–2 line *what/why* summary + brief edge-case bullets
     - **Key diff snippet (4–15 lines, `+`/`-` highlighted)** for **load-bearing logic** (state transitions, guards, SQL queries, parser branches, concurrency/lifecycle hooks, error handling) so the human sees *how* it works. Skip snippets for pure UI-layout boilerplate, imports, or mechanical wiring.
6. **Final View — Tests & Wiring:**
   - Compact table summarizing test coverage, fixtures, docs, and mechanical wiring.

---

## 5. Chat handoff (keep it ultra-brief)

When `pr-map.html` is generated, **do not duplicate the diagrams or slice summaries as a wall of text in chat.** Output only:
1. A 1–2 line TL;DR (plus 1 line for any critical side-effect callout, if applicable).
2. The HTML artifact path/link, shared per `hosts/<host>/host.md`.
3. A 1-line invitation to deep-dive (e.g., *"Open to browse, or ask me to zoom into any slice, node, or diff hunk."*).

---

## 6. On-demand deep-dive

- **Standalone:** Answer follow-up questions in chat (e.g. *"zoom into slice 2"*, *"show the full diff for node X"*, *"what happens on error in Y?"*) directly from the real code/diff with focused hunks and `file:line` links.
- **Inside Engineering:** The `pr-map` subagent is one-shot. All follow-up questions from the human route through the workflow manager per `roles/workflow-manager.md`—to the **Developer** for implementation/code ("how") questions, the **Architect** for design/plan ("why" or change) questions, and the **Review manager** for review questions.
