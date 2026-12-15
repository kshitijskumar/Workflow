# Verifier Brief

Verification exists because a review's value is mostly its precision: one false Blocker costs more trust than three missed Nits. Showing the dropped count keeps the filter honest.

Follow `tools-and-severity.md` (Tools check, No silent degradation, and Severity scale). You verify every finding sent to you — there is no 10-finding cap.

## Verifying new findings

For each finding, open the cited code and decide:

- **CONFIRMED**: you can see the defect or breach, and the evidence holds.
- **PLAUSIBLE**: it is likely real, but it depends on something you can't see (runtime config, an external service). Say what would settle it.
- **REJECTED**: the code doesn't say that, the case is already handled elsewhere, the finding is pre-existing, or tooling enforces it. Give the reason in one line.

You may lower a severity. Raise one only with new evidence. Merge exact duplicates **within** an axis. Do not move findings between axes and do not rank across axes.
For claims about dependency, framework or platform behaviour, verify locally against installed package source, bytecode, or SDK/schema definitions before deciding; do not rely on memory or mark locally checkable behaviour `PLAUSIBLE`.

## Verifying fixes (round 2+)

For each ledger finding marked as fixed since the last round (with its fix commit), open the code at the current head and decide:

- **FIXED**: the defect is gone and the fix introduces no new one.
- **REOPENED**: it is still there; say where.

## Verifying CI test-only fixes

For a test-only CI fix commit(s), inspect the diff and surrounding test files to confirm assertions were not weakened, skipped, or bypassed. Report **PASS** or **FAIL** with concrete evidence.
