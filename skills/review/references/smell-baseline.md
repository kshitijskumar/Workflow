# Smell Baseline (Fowler, _Refactoring_ ch. 3)

Three rules bind this baseline:

- **The repo overrides.** A documented standard always wins. Where the repo endorses something the baseline would flag, drop the smell.
- **Always a judgement call.** A smell is a labelled heuristic ("possible Feature Envy"), never a hard violation, and is never ranked above Minor.
- **Only in new or changed code.** Don't flag a smell the diff merely touches. Flag it only if the diff introduces or worsens it.

Each entry reads _what it is_ → _how to fix_:

- **Mysterious Name**: a name that doesn't reveal what it does or holds. → Rename it. If no honest name comes, the design is murky.
- **Duplicated Code**: the same logic shape in more than one hunk or file, or one that copies existing code the author could have called. → Extract it, or call the existing one.
- **Feature Envy**: a function that uses another object's data more than its own. → Move it onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together. → Bundle them into one type.
- **Primitive Obsession**: a raw string or number standing in for a domain concept. → Give the concept its own small type.
- **Repeated Switches**: the same `switch` or `if`-cascade on the same discriminator in several places. → Use polymorphism, or one shared map.
- **Shotgun Surgery**: one logical change forces scattered edits across many files. → Gather what changes together into one module.
- **Divergent Change**: one module is edited for several unrelated reasons. → Split it so each module changes for one reason.
- **Speculative Generality**: abstraction, params, or hooks for needs the spec doesn't have. → Inline it until a real need appears.
- **Message Chains**: `a.b().c().d()` navigation the caller shouldn't depend on. → Hide the walk behind one method.
- **Middle Man**: a unit that mostly just delegates. → Cut it and call the target directly.
- **Refused Bequest**: a subtype that ignores or overrides most of what it inherits. → Use composition instead of inheritance.
