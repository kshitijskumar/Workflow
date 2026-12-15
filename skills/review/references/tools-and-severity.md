# Tools Check, No Silent Degradation, and Severity Scale

- **Tools check**: start your reply with `Tools check: <output of git rev-parse HEAD> · <output of ls on one dependency path from the packet>`, run yourself.
- **No silent degradation**: if commands or tools you need fail (e.g. shell/sandbox errors, missing git history, unreadable dependency caches), do not silently fall back and return "No findings". Report `TOOL FAILURE: <what failed and what you could not check>` at the top of your reply, in place of the tools check if that failed.

## Severity scale

| Severity | Meaning |
|---|---|
| **Blocker** | Wrong results, data loss, security hole, crash on a realistic path, or a core spec requirement missing |
| **Major** | Likely bug on an edge path, partial requirement, missing test for new logic, hard violation of a documented standard |
| **Minor** | Robustness gap, unclear code, smell, small scope creep |
| **Nit** | Optional polish. Only report a Nit if there's room after more severe findings. |
