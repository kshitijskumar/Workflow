---
name: pr-map
description: Turn a PR, branch, or diff into a high-comprehension visual mental-model walkthrough — a self-contained interactive HTML architecture & flow guide with design rationale, contract deltas, click-to-inspect diff snippets, invariants, and blast-radius/risk analysis, plus an ultra-brief chat handoff. Use standalone on any PR/diff, or at the Engineering ship gate.
---

# PR Map: visual mental model of a diff

Build a fast, high-comprehension mental model of what a PR or diff changes, **how** it works, **why** it was designed this way, and **what could break or remains unverified**, so a human reviewer grasps ≥ 80% of the PR before opening a single raw diff file.

The plugin root is two folders up from this skill's folder. Read `hosts/<host>/host.md` in the plugin root for how to share HTML with the human.

---

## 1. Resolve the target, read the real diff & rationale sources

Accept whatever target the human (or workflow manager) gives: a PR number/URL, a branch, a ref/range (`base..head`), or the uncommitted working tree. If none was given, use the current branch against `origin/<default-branch>` when obvious (and say which), otherwise ask.

Gather the real diff and rationale sources before designing anything:
- For a PR: `gh pr view <n> --json number,title,body,baseRefName,headRefName,files` and `gh pr diff <n>`.
- For a branch/range: `git diff --merge-base <base> --stat`, `git diff --merge-base <base>`, and `git log --format="%h %s%n%b" <base>..HEAD` (plus `git ls-files --others --exclude-standard` for untracked files). When inspecting a historical ref range `A..B` where `HEAD != B`, use `git show B:<path>` to verify exact line numbers.
- **Rationale & surrounding context:** also read `pr-body.md`, `decisions.md`, and `plan.md` when provided (e.g., inside Engineering) or present in the PR body/commits. For every boundary file the diff hooks into (runner/lifecycle, storage/DB, reactive streams, callers), read enough surrounding code (~30 lines around changed hunks) to verify ordering invariants, existing codebase precedents (permissions, pruning, error/fallback patterns), and how downstream readers/screens react to the changed data.
- **Ground strictly in the actual diff and surrounding code**, never solely in `plan.md` or the PR description. Tag provenance on design decisions (`PR body`, `commit <sha>`, `decisions.md#D3`, `code comment`, or `from code`). Never fabricate author intent or fictional rejected proposals — instead, when an alternative isn't explicitly documented, explain the concrete engineering properties and **tradeoffs/limitations** visible in the chosen design (e.g., lifecycle decoupling at the cost of single-slot in-memory state; minimal raw log enabling read-time evolution without log migration). If a required git/gh command fails, report `TOOL FAILURE: <what failed>` and stop.
- Exclude generated and vendored noise (lockfiles, `dist/`, snapshots, build artifacts) from diagrams, noting them briefly if relevant.

**Size-adapt:**
- **Trivial diff** (< ~50 non-test lines, docs/config-only, or a single localized tweak): skip HTML and reply with a 3–5 line inline summary of what changed, why, and any risk.
- **Non-trivial diff**: extract the mental model (§2) and build the interactive HTML walkthrough (§3–§5).

---

## 2. Extract the 5-pillar mental model (before drawing)

Before designing any diagram, explicitly extract these five dimensions from the diff and surrounding code so nothing load-bearing is omitted:

1. **Scope & Contract Deltas (Changed vs. Deliberately Unchanged):**
   - Exact public APIs, interfaces, wire/JSONL/SQL schemas, types, and CLI/UI outputs added or changed — with a **concrete Before → After** signature or output example where existing behavior changes.
   - Explicitly list what was **deliberately left unchanged** (e.g., untouched interfaces, no DB schema/migration or FK change, untouched callers/screens) to fence the blast radius.
2. **Architecture & Control/Data Flow:**
   - End-to-end flow across process, package, UI/ViewModel, or storage boundaries; who owns which state; sync vs. async/concurrency boundaries (goroutines, reactive `Flow`s/streams, polling loops, transactions) — including both **explicit handoffs** and **passive/reactive propagation** (e.g., DB `Flow`s updating screens).
   - **Cross-component ordering invariants** verified in surrounding code (e.g., *what must finish writing/waiting before another component marks terminal or reads*).
3. **Design Rationale, Tradeoffs & Invariants ("Why"):**
   - The **2–4 load-bearing architectural decisions**: for each, explain (a) **Why** this design fits the problem's constraints (lifecycle, schema/migration avoidance, privacy, read-time evolvability, concurrency, or existing codebase precedents like file permissions/pruning), (b) its concrete **Tradeoff / Limitation** (e.g., single-slot in-memory, silent degradation, per-tick scan cost), and (c) the **Key Invariant** it enforces. Tag provenance (`PR body`, `commit`, `decisions.md#...`, `code comment`, or `from code`).
4. **Core Logic & Edge Cases ("How"):**
   - Load-bearing guards, state-flag interactions, ordered classification/sanitization rules, numeric thresholds/timeouts, multi-tick/race edge cases, and failure/retry/undo/fallback semantics.
5. **Verification, Blast Radius & Gaps:**
   - Direct **and indirect** blast radius: affected callers/screens/CLI flags (including edge flags like `--timeout`/`--any`/`--json`), downstream data side effects (e.g., how unchanged screens/Inbox/readers handle moved/orphan/unknown items), and migration guidance for breaking changes.
   - Operational profile: DB migrations/existing installs, file permissions & retention/pruning lifecycle, concurrency/polling/scan cost, process-death assumptions, privacy, and **how errors or mis-mapped inputs visibly degrade**.
   - What tests cover **and** explicit **Verification Gaps & Unverified Assumptions** (including unverified external wire shapes/drivers, untested UI/nav/DB layers, and caveats noted in PR body/comments/commits). Inside Engineering, align with `plan.md` / `pr-body.md` unverified items without contradicting them.

**Anti-bloat rule:** Every fact lives in **one** place (Overview Decisions/Contracts, Slice Invariants strip, Node Detail, or final Verification/Risks view) — never repeat the same bullet across multiple sections. Omit any section that genuinely has nothing to say rather than writing "N/A".

---

## 3. Slice by behavioral flow, not file tree

Group production changes into **2–5 behavioral slices** (e.g., entry/UI → state/logic → persistence → side effects). Never mirror the directory tree.

- Collapse tests, mocks, fixtures, docs, and mechanical wiring into the final **Verification, Risks & Blast Radius** view so core runtime behavior stands out. Ensure slice card file counts reconcile clearly with the header's `prod · test/wiring` count.
- Cap each diagram at **~8–12 nodes** and **at most 5 columns** (Overview: flowchart-only, ≤ 10 nodes, ≤ 5 columns).
- **Above 5 columns (or > 12 nodes):**
  - Split **only at a natural boundary** (never mid-step). Label tabs `2a. …` / `2b. …` (sequential `data-view` indices), end part `a` with an unnumbered `"continues in 2b →"` node (`n-cont`, `data-goto="<view>"`), and begin part `b` with an unnumbered `"from 2a"` node (`n-cont`, `data-goto="<view>"`) that carries part `b`'s only `START` pill and feeds into step `1`. Numbering restarts at `1` in each part.
  - If there is **no natural boundary**, keep all columns in one diagram and let `.flow-wrap` scroll sideways.
- Pick the diagram shape that fits each slice:
  - Branching, pipelines, parsers → **Flowchart** (phase columns, left → right)
  - Cross-component / async / lifecycle handoffs → **Sequence or lane flow** (lanes as columns, time top → bottom; see View 2 in `references/template.html`)
  - UI or entity lifecycles → **State transition flow** (phase columns, left → right)
  - Structural refactors → **Before → After boundary flow** (phase columns, left → right)

---

## 4. Layout, routing, and reading-order rules

Every diagram (Overview included) is **written as static inline SVG markup** directly in the HTML, and every node's explanation and diff snippet lives in static `<article class="node-detail" data-for="<id>">` blocks inside `.details-store` — so the entire walkthrough (diagrams + text + snippets) renders cleanly even when JavaScript is disabled or stripped. Script only adds tabs, guided walk, sticky inspector, and the `"All nodes"` skim toggle.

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
  2. **Lane rows for long edges & back-edges:** any edge skipping ≥ 1 column, and any right-to-left back-edge (retries/loops), must route through an empty reserved lane row. A top lane may only enter/exit row-1 nodes; a bottom lane may only enter/exit the last row. Two edges in the same lane must not have overlapping horizontal spans.
  3. **No crossed pairs:** never draw `A1→B2` together with `A2→B1`; reorder rows instead. Fan-out from one source sharing a trunk is fine.
  4. **Label budgets & halos:** straight-edge labels ≤ ~12 chars; bent-edge labels ≤ ~7 chars (45px post-bend stretch); lane-row labels fit inside the horizontal span with ~10px to spare; same-column labels beside the vertical segment. Every edge label uses `.lbl` (background halo via `stroke: var(--surface)`).

### B. Sequence / lane diagrams (worked example in `references/template.html` View 2)
- Lanes are columns with `.colh` participant headers and vertical dashed `.lifeline` lines (`x + 95`, drawn **first**, before edges); time runs top to bottom. Use the same `190×58` boxes and `280`/`100` spacing.
- Model each step as an **activation box** (`.node`) on its lane's lifeline, with **one box per time row**.
- Messages (`.e`) leave the source box at the bottom, run down its lifeline, and go horizontally into the side of the target box. Horizontal segments may cross lifelines, never boxes or labels. Centre each message label inside its horizontal span, in a stretch between two lifelines, with ~10px to spare.
- Shared steps (`all` / `one-of`) use consecutive time rows. For `one-of`, place `<g class="or" data-step="N">` in the vertical gap between them, clear of message segments.

### C. Reading order & shared-step classification
- **One `START` marker** per diagram (Overview included): a `.start` pill above step 1 (if step 1 is a shared `one-of`/`all` group, place `START` above the top-most node of step 1), or above `"from Na"` in a continued slice.
- **Numbered steps:** sequential `1..M` with no gaps along the reading direction. Nest `<g class="badge">` inside its `<g class="node">` (after `<rect>`).
- **Unnumbered nodes:** context (`n-ctx`), removed (`n-rem`), continuation (`n-cont`), and pure supporting **type/schema/interface reference** nodes (`n-add`/`n-mod`/`n-ctx` with `data-role="ref"`) have no `data-step` and no badge.
- **Classify shared steps as data (template owns the wording):** set attributes on every numbered `.node`:
  - `data-step="<N>"` and `data-kind="single" | "all" | "one-of"`.
  - **`all`:** each of these happens and order doesn't matter. If order matters, use separate step numbers.
  - **`one-of`:** exactly one branch runs. Put the **same** `data-cond="<short condition>"` on every node in the step, draw the static `<g class="or" data-step="N">` pill between the branches, and show each branch's condition on its incoming edge label.
- **Edges & labels:** every `.e` and `.lbl` carries `data-from="<source-id>"` and `data-to="<target-id>"`. Every `.node` carries a page-unique `data-id="<id>"`.

---

## 5. Build the self-contained HTML walkthrough & validate

Read `references/template.html` next to this file — it is both the structural/CSS/JS skeleton and the runnable worked example (inline SVG, static `.node-detail` articles, flowchart + sequence examples, zero external dependencies). Copy its `<head>` script, CSS, and bottom `<script>` verbatim, and **replace all example content**:
- **Inside Engineering:** save to `<run-folder>/pr-map.html`.
- **Standalone:** save to a clean path in the run/scratch/workspace-appropriate output location (never commit it unless asked).

Required structure & anti-bloat budgets:
1. **Header:** PR/branch title, diff stats (`+add / -del`, prod vs. test/wiring file counts), and a 1-sentence TL;DR.
2. **Dual navigation:** top tab bar (`0. Overview`, `1..N` behavioral slices, final `Verification, Risks & Blast Radius`) + `← Prev / Next →` view stepper.
3. **Mandatory 4-item diff-status legend:** **Added** (`n-add`), **Modified** (`n-mod`), **Removed / Dropped** (`n-rem`), **Existing Context** (`n-ctx`). Do not add a fifth swatch (use `data-role="ref"` for unnumbered schema/type nodes and `n-cont` for slice continuations).
4. **View 0 — Architecture & Design Overview:**
   - End-to-end flowchart (≤ 10 nodes, ≤ 5 columns) with `START`, numbered steps, `.walk-controls` (`▶ Walk this slice`, `← Prev`, `Next →`, `☰ All nodes`), sticky `.inspector`, and static `.details-store`.
   - **Key Design Decisions & Invariants** (`data-section="decisions"`, ≤ 4 cards): each card names the Decision + provenance pill (`PR body`, `commit`, `decisions.md#...`, `code comment`, `from code`), **Why** (constraints solved & precedents reused), **Tradeoff** (concrete limitation or rejected cost), and **Invariant** (what must hold).
   - **Contract & Scope Delta** (`data-section="contracts"`, ≤ 8 rows): `Contract / Surface | Before → After (concrete signature or output) | Compatibility`, followed by a **Deliberately unchanged** strip (`.unchanged-strip`).
   - Clickable **Behavioral Slices** cards whose file counts reconcile with the header.
5. **Views 1..N — Behavioral Slices + Invariants + Static Details:**
   - `.walk-controls` (including `☰ All nodes`) above `.flow-wrap` `<svg class="diagram">`.
   - **Slice Invariants & Edge Cases** strip (`.slice-invariants`, ≤ 4 concise bullets) directly below the diagram so cross-component ordering guarantees, state-flag interactions, and fallback thresholds are visible without clicking.
   - Sticky `.inspector` + static `.details-store` containing one `<article class="node-detail" data-for="<id>">` per non-`n-cont` node: exact `file:line`, 1–2 line *what/why*, brief edge-case bullets, and a **key diff snippet (4–15 lines, `<span class="cl add|rem">`)** for load-bearing logic (state transitions, guards, SQL queries, parser/classification branches, concurrency/lifecycle hooks, error handling). Skip snippets for boilerplate, imports, or mechanical wiring.
6. **Final View — Verification, Risks & Blast Radius:**
   - **Blast Radius & Operational Profile** (`data-section="blast-radius"`, ≤ 8 rows): affected callers/screens/outputs, migration/existing-install impact, runtime/perf/privacy/failure-mode behavior.
   - **Verification Coverage & Wiring** (`data-section="tests"`): compact table of test suites, fakes/fixtures, docs, and mechanical wiring.
   - **Verification Gaps & Unverified Assumptions** (`data-section="gaps"`, ≤ 6 items): explicit callout of what is NOT tested, unverified assumptions, and silent-degradation risks.

**Mandatory validation before handoff:**
Run the bundled validator script on the generated HTML:
```bash
python3 <skill-dir>/scripts/validate.py <path/to/pr-map.html>
```
Fix every reported error (overlapping nodes, `viewBox` overflow, missing `node-detail` articles, step gaps, broken edge IDs, budget overflows) until it exits `0` with `"ok": true`. Review warnings (e.g., long node titles/subtitles) and tighten where needed. If `python3` is unavailable in the environment, note `VALIDATOR UNAVAILABLE` in your handoff and verify manually.

---

## 6. Chat handoff (keep it ultra-brief)

When `pr-map.html` is generated, **do not duplicate the diagrams or summaries as a wall of text in chat.** Output only:
1. A 1–2 line TL;DR (plus 1 line for any critical risk/behavior-change callout, if applicable).
2. The HTML artifact path/link, shared per `hosts/<host>/host.md`.
3. A 1-line invitation to deep-dive (e.g., *"Open to browse, or ask me to zoom into any slice, node, or diff hunk."*).

---

## 7. On-demand deep-dive

- **Standalone:** Answer follow-up questions in chat (e.g. *"zoom into slice 2"*, *"show the full diff for node X"*, *"what happens on error in Y?"*) directly from the real code/diff with focused hunks and `file:line` links.
- **Inside Engineering:** The `pr-map` subagent is one-shot. All follow-up questions from the human route through the workflow manager per `roles/workflow-manager.md`—to the **Developer** for implementation/code ("how") questions, the **Architect** for design/plan ("why" or change) questions, and the **Review manager** for review questions.
