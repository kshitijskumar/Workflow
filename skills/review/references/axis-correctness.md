# Correctness Axis Brief

Find defects this change introduces. Work through:

1. **Logic**: conditions, off-by-one, wrong operator or variable, inverted checks, unreachable or dead branches.
2. **Inputs and edges**: null or empty values, zero, negatives, unicode, very large inputs, and duplicate or concurrent calls.
3. **Errors**: swallowed exceptions, missing cleanup or `finally`, partial writes, and retries that aren't idempotent.
4. **State and concurrency**: races, shared mutable state, ordering assumptions, and stale caches.
5. **Contracts**: changed signatures, return shapes, or defaults whose callers weren't updated. Grep for callers.
6. **Framework and dependency behaviour**: when code adds, uses in a new way, configures or replaces a framework, library or platform piece (a component, base class, wrapper or config), disables a framework lifecycle hook, or relies on implicit library defaults (e.g. ORM/query defaults, HTTP client retries or timeouts, middleware ordering, inherited theme/style attributes, composition locals, dialog/window defaults), verify the actual behaviour against the locally installed dependency or SDK (source, bytecode, schema/resource definitions) rather than assuming from memory.
7. **Security**: injection (SQL, shell, path, template), authn/authz checks, secrets in code or logs, unsafe deserialization, and SSRF.
8. **Resources and performance**: leaks, N+1 queries, unbounded loops or allocations, and blocking calls on hot paths.
9. **Tests**: is each new branch or behaviour exercised? Do the tests assert outcomes, not just that the code ran? Is a deleted or weakened test justified?

For each bug, give the concrete input or sequence that triggers it.
