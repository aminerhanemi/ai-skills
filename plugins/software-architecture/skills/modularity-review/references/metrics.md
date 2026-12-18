# Modularity metrics: what they mean and how to read them

All of these need interpretation. They find *where to look*; reading the code decides *what is wrong*.

## Cohesion: do the parts belong together?

From best to worst. Use it as vocabulary in reviews, not as a score.

| Kind | Parts are together because… | Example |
|---|---|---|
| Functional | they all serve one purpose and the module has everything it needs | A `pricing` module computing prices, discounts and taxes for an order |
| Sequential | one part's output is the next part's input | parse → validate → normalize |
| Communicational | they work on the same data or feed the same output | save a record, then send a notification built from it |
| Procedural | they must run in a given order | |
| Temporal | they happen at the same time, not for the same reason | everything that runs "on startup" |
| Logical | they are about the same kind of thing but do unrelated work | `StringUtils`, `DateHelpers` |
| Coincidental | they happen to be in the same file | `misc`, `common`, `helpers` |

**The split test:** if dividing a module would force lots of calls back and forth between the halves, it is cohesive; splitting it only adds coupling. If the halves would barely talk, they were never one module.

**Structural lack of cohesion (LCOM):** in a class or module, group the functions by the data (fields, state) they use. If the groups don't overlap, the module is really several modules sharing a file. This is the most reliable cohesion signal you can check mechanically, and it finds the "shared utility" classes that block splitting a monolith. It cannot tell you whether pieces *logically* belong together.

## Coupling: how many connections?

- **Afferent coupling (Ca), incoming:** how many other modules depend on this one. High Ca = many will break if it changes.
- **Efferent coupling (Ce), outgoing:** how many modules this one depends on. High Ce = it breaks when any of them changes.
- Mnemonic: **a**fferent **a**rrives, **e**fferent **e**xits.

## Derived metrics

| Metric | Formula | Reads as |
|---|---|---|
| Instability | I = Ce / (Ca + Ce) | 0 = everyone depends on it, it depends on nothing (stable, hard to change). 1 = depends on others, nobody depends on it (unstable, free to change) |
| Abstractness | A = abstract elements / concrete elements (interfaces, abstract classes, protocols vs classes, functions) | 0 = all implementation. 1 = all abstraction |
| Distance from the main sequence | D = \|A + I − 1\| | 0 = healthy balance. Near 1 = in a bad zone |

**Zones:**
- **Zone of pain** (low A, low I): concrete code that many depend on. Every change ripples; refactoring is expensive. Typical: a shared "core" or database layer full of concrete classes. Fix: introduce interfaces at its boundary, or reduce who depends on it.
- **Zone of uselessness** (high A, high I): abstractions nobody uses. Fix: delete or inline them.

**Healthy direction:** dependencies point from unstable modules toward stable ones (the *stable dependencies* principle). An edge from a stable, heavily used module to a volatile one is a design smell even without a cycle.

## Reading the numbers responsibly
- Small modules (a handful of files) give extreme values; ignore D for them unless they sit on the hot path.
- Type-only imports still count as coupling (connascence of name and type), just the weakest kind.
- Some modules *should* be in the zone of pain: a stable domain model or a utility library with a frozen API. The question is whether it changes often.
- Compare a module's numbers over time, not with another project's.

## Complexity

**Cyclomatic complexity (CC)** counts independent paths through a function (each `if`, loop, `case`, `&&`, `||` adds one). Common industry threshold: under 10. Aim lower (around 5) unless the problem itself is algorithmically complex. Above about 50, no amount of test coverage makes the code safe to change.

Always ask: is this complexity **essential** (the problem is complex) or **accidental** (poor factoring)? A large function that can be broken into named steps is accidental.

Size is a cheaper proxy: files over a few hundred lines and functions over a screen are where cohesion usually broke.

## Dependency cycles

A cycle between modules (A → B → … → A) means none of them can be understood, tested, reused or extracted alone. Cycles grow quietly, often one automatic IDE import at a time, and turn a codebase into a big ball of mud. Treat any cycle between modules as a top finding, and guard against new ones with an automated check.

**Typical fixes:**
- Move the shared piece into a third, lower module both can depend on.
- Invert one dependency: the lower module defines an interface; the higher one implements it.
- Replace a direct call with an event or callback when the dependency is "notify someone that X happened".
