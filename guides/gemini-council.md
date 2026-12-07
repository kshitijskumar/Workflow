### Council-arch on Gemini 4 Neon
The workflow manager runs council-arch through the Antigravity CLI (`agy`) in headless mode, instead of starting `workflow:council-arch`. Everything else about the role is unchanged.

#### Before the run
1. Check `agy models` lists `gemini-4-neon-medium` (or the effort the human asked for: `-low`, `-high`, `-xhigh`). If `agy` is missing, not signed in, or the model isn't listed, tell the human and ask whether to fall back to `workflow:council-arch`. [HUMAN]
2. Run `agy` outside the Bash sandbox: it opens a local port and writes under `~/.gemini/`.

#### First round
Run it from the repo root, so the repo is its workspace:
```
agy -p "<brief>" --model gemini-4-neon-medium --mode plan --output-format json --print-timeout 900s
```
The brief is what `workflow:council-arch` would get: "You are Council-arch in a workflow run. Read your role file first and follow it, along with the "Common instructions" and "Engineering" sections of workflow.md. Do not edit files." followed by the absolute paths of the role file, `workflow.md`, `guides/planning-lens.md` and the run folder files for the step.

`--mode plan` keeps it read-only. It can still read the repo and the run folder.

#### Reading the result
1. The JSON has `conversation_id`, `status`, `response` and `denied_actions`.
2. `response` is council's reply. Relay it word for word, like any agent's reply.
3. Save `conversation_id` to `<run folder>/council-arch-session.txt`. Every later council round resumes it, so council stays the same agent for the whole run.
4. A denied action still reports `SUCCESS`. If `denied_actions` is not empty, or `response` has no `VERDICT:` line, tell the human what was denied and ask whether to rerun or fall back. Never fill the gap yourself.
5. Exit code 3 means it timed out. Rerun once with a longer `--print-timeout`, then ask the human.

#### Later rounds
Resume the same conversation with the architect's reply and the updated plan, by path:
```
agy -p "<message>" --conversation <conversation_id> --model gemini-4-neon-medium --mode plan --output-format json --print-timeout 900s
```
