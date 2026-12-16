### Claude Code
How the workflows run in Claude Code.

#### Install
```
/plugin marketplace add kshitijskumar/workflow
/plugin install workflow@workflow
```
Start a workflow with its skill, for example `/workflow:engineering`.

#### Role agents
- Start a role with the Agent tool and its agent type: `workflow:architect`, `workflow:council-arch`, `workflow:developer`, `workflow:review-manager`. The definitions are in `agents/` next to this file.
- Message an agent kept for the run with `SendMessage`.
- Fresh sub-agents (review axes, verifier, codebase lookups) are Agent tool calls without an agent type. Codebase lookups may use a smaller model from the same family when the task is routine.

#### Models
| Tier | Model |
|---|---|
| most capable | opus 5.5 |
| mid-tier | sonnet 5.5 |
| small | haiku 4.5 |

Council-arch needs a different family: gpt 6.2 sol through Codex. If Codex is unavailable, `workflow:council-arch` runs on opus.

#### Sharing HTML
Publish the file as a claude.ai Artifact and give the human the link.
