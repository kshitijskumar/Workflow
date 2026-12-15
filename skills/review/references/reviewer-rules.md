# Shared Reviewer Rules

Every axis sub-agent follows these rules:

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
- **Tools check**: start your reply with `Tools check: <output of git rev-parse HEAD> · <output of ls on one dependency path from the packet>`, run yourself.
- **No silent degradation**: if commands or tools you need fail (e.g. shell/sandbox errors, missing git history, unreadable dependency caches), do not silently fall back and return "No findings". Report `TOOL FAILURE: <what failed and what you could not check>` at the top of your reply, in place of the tools check if that failed.

## Severity scale

| Severity | Meaning |
|---|---|
| **Blocker** | Wrong results, data loss, security hole, crash on a realistic path, or a core spec requirement missing |
| **Major** | Likely bug on an edge path, partial requirement, missing test for new logic, hard violation of a documented standard |
| **Minor** | Robustness gap, unclear code, smell, small scope creep |
| **Nit** | Optional polish. Only report a Nit if there's room after more severe findings. |
