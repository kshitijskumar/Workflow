### Antigravity
How the workflows run in the Antigravity CLI (`agy`) on Gemini models.

#### Install
```
curl -fsSL https://antigravity.google/cli/install.sh | bash
agy                                   # sign in once, interactively
agy plugin install https://github.com/kshitijskumar/Workflow
```
Start the session you talk to with `agy --model gemini-4-neon-medium`, then run a workflow with its skill, for example `/workflow:engineering`.

#### Role agents
- Start a role with `invoke_subagent`, with `model: inherit`, in the same workspace as the session (not `branch`, which gives the subagent its own git worktree). Its prompt is: "You are the <Role> in a workflow run. Read your role file first and follow it, along with the "Common instructions" and "Engineering" sections of workflow.md (for the review manager, only the "Run folder and tool failures" and "Review" sections)." followed by the absolute paths the step gives it. Council-arch never edits files.
- Note each kept role's conversation ID in `<run folder>/sessions.md` when you start it.
- Message a kept role with `send_message` to its conversation ID. An idle subagent wakes up with all its earlier context. Never start a second agent for a role that is already running.
- Fresh sub-agents (review axes, verifier, codebase lookups) are `invoke_subagent` calls from the role that needs them, also with `model: inherit`.
- Approval requests from any subagent come up to the human's session. Pass them on; never approve on the human's behalf.

#### Models
Every role, and every sub-agent, uses the session's model (`model: inherit`). Antigravity subagents can't be given a specific model, and the `pro` and `flash` tiers may map to older models, so the tiers in workflow.md all map to the session's model. Start with `gemini-4-neon-medium`, which matches the Medium effort every role uses.

Every role uses a Gemini model, so council-arch uses the same family as the architect.

#### Sharing HTML
Save the file in the run folder and give the human its path.
