# Shared Axis Reviewer Rules

Every axis sub-agent follows these rules (together with `tools-and-severity.md`):

- Read the **full file** around every hunk, plus the direct callers and callees of changed functions. Never judge from the diff alone. Untracked files have no diff: read them whole.
- Only report problems **introduced or made worse by this diff**. If you notice a pre-existing issue, put it under "Pre-existing (FYI)" and keep it to one line.
- Every finding needs:
  - `path:line` (line in the new version)
  - a severity: **Blocker**, **Major**, **Minor**, or **Nit**
  - a one-sentence claim
  - the **evidence**: the quoted code, plus the rule, spec line, or concrete failing input
  - a fix in one or two lines
- Tag a finding `Design` when fixing it would change the approach or structure, not just a few lines.
- If you can't name concrete evidence, it is not a finding. Leave it out.
- Skip anything a linter, formatter, or type checker in this repo already enforces.
- Review every changed file **before** choosing what to report. Then report at most **10 findings, the most severe first**.
