# Hosts
A host is the tool the workflows run in. The workflow files outside this folder don't depend on any host. Everything that does lives here, one folder per host.

To add a host, create `hosts/<host>/host.md` with these sections:
- **Install**: how to install the plugin and start a workflow.
- **Role agents**: how to start a role agent that is kept for the run, how to message it later, and how to start a fresh sub-agent.
- **Models**: which model each tier in workflow.md's model table maps to, and what council-arch uses for a different family.
- **Sharing HTML**: how to give the human an HTML file.

Put any files the host needs (agent definitions, configs) in the same folder. If the host needs a plugin manifest at the repo root, point it into this folder where the host allows it.
