# Review Report Format (`reviews/round-<n>.md`)

Write `reviews/round-<n>.md` in the review folder in this exact shape:

```markdown
# Review: <branch | PR #n> since <fp> (<merge-base short SHA>)
<N files, +A/−D lines> · Round <n> · Spec: <source | PR description only (weak) | none> · Standards: <files | baseline only>

## Ledger since last round
Fixed: R1-C1, R1-S3 · Reopened: R1-C2 · Countered: R1-S2 · Declined: R1-T4 · Still open: …   (omit in round 1)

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
