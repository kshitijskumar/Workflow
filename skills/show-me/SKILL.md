---
name: show-me
description: Help the user understand the current topic visually with concise diagrams, code-shape sketches, and focused HTML artifacts.
---

<!-- Adapted from https://github.com/humanlayer/skills/tree/main/plugins/show-me/skills/show-me (MIT License, Copyright (c) 2026 HumanLayer). Changes: model invocation allowed; HTML is shared the way the host says instead of opened locally; terminal-readable views preferred inline; examples condensed into a view-selection table. -->

Help the user understand the current topic visually. Skip the preamble, keep prose brief, and pick the smallest view that makes the key point clear.

| What you're explaining | View type | Delivery |
|---|---|---|
| Logic or algorithm | Pseudocode | Inline plain text |
| Runtime control flow | Call tree | Inline plain text |
| UI structure, state & module boundaries | Component tree | Inline plain text |
| File responsibility or broad refactor | Shallow file tree | Inline plain text |
| Change to an existing shape (component, files, call tree, control flow) | Focused `diff` matching the shape | Inline plain text |
| Mostly new code or copyable target shape | Complete code block | Inline plain text |
| Component interaction, sequence, or data flow | Mermaid diagram | HTML file (terminals render Mermaid as raw source) |
| Visual UI, layout, state comparison, or dense concept | Focused HTML diagram, infographic, or short slide deck | HTML file |

### Rules
- **Inline views** must read cleanly as plain text in a terminal.
- **HTML artifacts:** write one focused HTML file matching the product's colors, typography, spacing, and components with real labels and data (supporting desktop and mobile). Save it in the run folder when there is one, and share it per `hosts/<host>/host.md` in the plugin root (the machine may be headless, so a local `open` may show nothing).
- **Focus:** place each visual next to the short text it supports, keeping only the calls, files, props, states, and boundaries needed for the current question. Use your judgement and don't overwhelm the user.
