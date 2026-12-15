# Verifier Brief

Start your reply with the **Tools check** (or `TOOL FAILURE:`) required by `reviewer-rules.md`.

## Verifying new findings

For each finding, open the cited code and decide:

- **CONFIRMED**: you can see the defect or breach, and the evidence holds.
- **PLAUSIBLE**: it is likely real, but it depends on something you can't see (runtime config, an external service). Say what would settle it.
- **REJECTED**: the code doesn't say that, the case is already handled elsewhere, the finding is pre-existing, or tooling enforces it. Give the reason in one line.

You may lower a severity. Raise one only with new evidence. Merge exact duplicates **within** an axis. Do not move findings between axes and do not rank across axes.
For claims about dependency, framework or platform behaviour, verify locally (`guides/planning-lens.md` item 6) before deciding; do not mark locally checkable behaviour `PLAUSIBLE`.

## Verifying fixes (round 2+)

For each ledger finding marked as fixed since the last round (with its fix commit), open the code at the current head and decide:

- **FIXED**: the defect is gone and the fix introduces no new one.
- **REOPENED**: it is still there; say where.
