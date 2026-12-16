# Planning lens
What the architect plans against and council-arch reviews against. It is a list of things to think through, not a form to fill: the plan mentions an item only where it shapes the design or needs a decision, and council reports only what the plan gets wrong or misses.

Apply each item to the paths a user can realistically hit, not to speculative ones.

## Design
1. Standards: the documented rules (AGENTS.md, CLAUDE.md, ADRs) the change touches.
2. Existing pattern: where the repo already does this kind of thing. Follow it, or say why not. Weigh 2-3 concrete options only when no existing pattern or constraint decides it.
3. Fit, don't bolt on: if this requirement had existed from day one, what would the affected code look like? Prefer that shape when it costs about the same. If the plan bolts on instead, say why.
4. Data model: trace every read, write, lookup and ordering the requirements need through the proposed types and tables. A model that fits those access patterns is not over-engineering; a helper or layer for a need the spec doesn't have is.
5. Contracts: every changed signature or model, and its callers. Migrate all callers and delete the old path in the same change; no compatibility layer unless a requirement needs one. Remove code the change makes dead.
6. External contracts and defaults: for every framework, library or platform piece the change adds, uses in a new way, configures or replaces, verify what it does by default and what the design relies on it to do at the resolved version against locally installed dependencies or platform definitions (package source, caches, bytecode, SDK/schema files) — never from memory. When replacing or overriding one, also check what the old one provided that the new one doesn't (e.g. ORM or query defaults, HTTP client retries/timeouts, middleware ordering, inherited config/style or UI component defaults).

## Behaviour
7. State and lifecycle: loading, empty, missing, and deleted while in use. When opting out of a framework or runtime lifecycle mechanism, trace everything that stops refreshing or cleaning up automatically (e.g. bypassing connection/session pooling, custom caching or invalidation, disabling activity recreation).
8. Concurrency and ordering: double taps, dismiss or back during an operation, work still running when the screen goes away, which of several sources emits first, an operation that runs twice.
9. Failure paths: for every I/O or store call, what the user sees when it fails, and that a failure halfway leaves consistent state.
10. Data: schema or storage changes, migration or reinstall, defaults.
11. Security, privacy, performance: only where the change touches them.

## Proof
12. Tests: each requirement, and each failure or ordering case the plan handles, has a test that would fail if it broke.

## Changing this lens
- Add an item only when a review finding shows something got past planning. Remove an item that hasn't caught anything.
- Repo-specific rules belong in that repo's AGENTS.md, not here.
- If a lint rule, test or check can enforce a lesson, add that instead of a line here.
