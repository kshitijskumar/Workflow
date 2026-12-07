### Antigravity
How the workflows run in the Antigravity CLI (`agy`) on Gemini models.

#### Install
```
curl -fsSL https://antigravity.google/cli/install.sh | bash
agy                                   # sign in once, interactively
agy plugin install https://github.com/kshitijskumar/Workflow
```
Start the session you talk to with `agy --model <model>`, then run a workflow with its skill, for example `/workflow:engineering`.

#### Role agents
Each kept role (architect, council-arch, developer, review manager) runs as its own headless `agy` conversation, so it can use its own model. Antigravity subagents only take a tier (`inherit`, `flash`, `pro`), not a model.

Start a role from the repo root:
```
agy -p "<brief>" --model <model> --output-format json --print-timeout 900s
```
The brief is: "You are the <Role> in a workflow run. Read your role file first and follow it, along with the "Common instructions" and "Engineering" sections of workflow.md (the "Review" section for the review manager)." followed by the absolute paths the step gives it. Add `--mode plan` for council-arch, which never edits files.

Message it later by resuming its conversation:
```
agy -p "<message>" --conversation <conversation_id> --model <model> --output-format json --print-timeout 900s
```

Reading each reply:
1. The JSON has `conversation_id`, `status`, `response` and `denied_actions`. `response` is the agent's reply.
2. Save each role's `conversation_id` in `<run folder>/sessions.md` the first time, and reuse it for every later message.
3. An action that needed approval is skipped and the run still reports `SUCCESS`. If `denied_actions` is not empty, tell the human what was denied and ask how to continue. Allow the developer's build and test commands in `~/.gemini/antigravity-cli/settings.json` under `permissions.allow` so they aren't denied.
4. Exit code 3 means it timed out. Rerun once with a longer `--print-timeout`, then ask the human.

Fresh sub-agents (review axes, verifier, codebase lookups) use `invoke_subagent` inside the role's own session, and run on that session's model.

#### Models
| Tier | Model |
|---|---|
| most capable | gemini-4-neon-high |
| mid-tier | gemini-4-neon-medium |
| small | gemini-4-hydrogen-low |

Every role uses a Gemini model, so council-arch uses the same family as the architect.

#### Sharing HTML
Save the file in the run folder and give the human its path.
