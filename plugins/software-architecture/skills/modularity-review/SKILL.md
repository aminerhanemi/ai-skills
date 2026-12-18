---
name: modularity-review
description: Review and improve how code is split into modules and how they depend on each other, using cohesion, coupling (incoming/outgoing, instability, abstractness, distance from the main sequence), connascence, dependency cycles and complexity. Use when reviewing a codebase or pull request for structural health, before splitting or migrating a monolith, when a module feels hard to change, when writing code that adds dependencies between modules, or when setting up automated architecture checks. Language agnostic.
---

# Modularity review

Modularity is the implicit characteristic almost nobody writes in requirements, yet every long-lived codebase needs it. Code drifts toward disorder unless someone spends effort to keep it ordered; this skill is that effort, made routine.

A **module** here is any logical grouping of related code: package, namespace, folder, library, component. What matters is how modules are grouped (cohesion) and how they are wired together (coupling and connascence).

## Pick the mode

| Situation | Mode |
|---|---|
| "Review the structure of this codebase", migration or split planning, tech-debt assessment | **A. Codebase review** |
| Reviewing a pull request or a diff | **B. Change review** |
| Writing code that adds or moves dependencies | **C. While coding** |
| "Stop this from getting worse" | **D. Govern** (fitness functions and checklists) |

---

## A. Codebase review

### Step 1 — Map the modules
Decide the unit of analysis with the user or from the repo: top-level source folders, packages, workspaces or libraries. Note the **intended** rules if any exist (architecture docs, ADRs, a layer rule in the technical spec, `docs/architecture/characteristics.md`).

### Step 2 — Measure coupling
Run the bundled script for a fast, language-agnostic dependency graph:

```bash
python3 scripts/module_graph.py <source-root> --depth 1 [--alias '@/='] [--edges] [--forbid 'ui->storage']
```

Give `--alias PREFIX=PATH` for TS/JS path aliases (PATH relative to the analyzed root), `--edges` to list every dependency with the import that causes it, and `--forbid 'from->to'` to check a layer rule. It reads imports in JS/TS, Python, Java/Kotlin, C# and Go, groups files into modules by folder depth, and prints per module: incoming (Ca) and outgoing (Ce) dependencies, instability, an abstractness estimate, distance from the main sequence, file and line counts, plus every **dependency cycle**. It is regex-based: treat its numbers as a map, not a verdict, and confirm surprising edges by reading the code. If the stack has a dedicated tool (see the fitness-functions reference of the `architecture-characteristics` skill), prefer it.

Read the numbers with [references/metrics.md](references/metrics.md):
- **Cycles** between modules are the first thing to fix: no module in a cycle can be reused, tested or extracted alone.
- **Instability** I = Ce / (Ca + Ce): near 0 means many depend on it (must be stable), near 1 means it depends on many (easy to break). Dependencies should point toward more stable modules.
- **Distance from the main sequence** D = |A + I − 1|: high D in the *zone of pain* (concrete and heavily depended on: changes ripple everywhere) or the *zone of uselessness* (abstract and unused).
- **Size and complexity hot spots**: very large files or functions are where cohesion usually broke.

### Step 3 — Judge cohesion
Metrics can't tell whether things *belong* together; you have to read. For each large or suspicious module ask:
- Does everything in it serve one purpose (functional cohesion), or is it a bag (`utils`, `helpers`, `common`, `manager`)?
- Would splitting it force many calls back and forth between the halves? If yes, it is cohesive; leave it.
- Do groups of functions use disjoint data (a class whose methods split cleanly by the fields they use)? That is structural lack of cohesion: a split candidate.

### Step 4 — Check how things are coupled (connascence)
Coupling counts say *how much*; connascence says *how badly*. Look for the forms in [references/connascence.md](references/connascence.md), especially across module boundaries:
- Magic values both sides must agree on (meaning), long positional parameter lists (position), duplicated algorithms that must stay identical (algorithm).
- Call-order requirements (execution), timing and race dependencies (timing), values in different places that must change together (values), shared mutable structures (identity).

Apply the two rules: **convert strong forms to weaker ones**, and **the farther apart two pieces are, the weaker their coupling must be**. Strong connascence inside one module is fine; the same across modules or services is a finding.

### Step 5 — Compare with the intended structure
Check the dependency graph against the intended rules (layers, "UI never touches storage", domain independent of frameworks). List every violating edge with file and line.

### Step 6 — Report
Use [templates/modularity-report.md](templates/modularity-report.md). Order findings by risk:
1. Cycles and rule violations (they compound).
2. Zone-of-pain modules on the change hot path.
3. Strong connascence across boundaries.
4. Low-cohesion modules and size hot spots.

For each finding give the **smallest refactoring** (extract interface, move function, introduce a named constant or parameter object, invert a dependency, split along the data the methods use) and the **fitness function** that keeps it fixed.

Review is read-only: don't change the code under review unless the user asks.

---

## B. Change review (pull requests)

For the diff only:
- New imports between modules: allowed by the intended rules? Do they create a cycle (run the script before and after if unsure)? Do they point toward a less stable module?
- New strong connascence across a boundary: magic values, positional parameters, duplicated logic, required call order, shared mutable state.
- Cohesion: is new code placed where its data and callers live, or dropped in a `utils` bag?
- Complexity: functions whose branching grew past the team's threshold.
- The team's code-completion checklist, if one exists ([references/checklists.md](references/checklists.md)).

Report as review comments tied to file and line, each with a concrete alternative.

---

## C. While coding

- Put new code next to the data and behavior it belongs with; don't create `utils`/`helpers` modules.
- Depend on interfaces at module boundaries; keep concrete details inside.
- Across boundaries, use the weakest connascence available: names and types, named constants, parameter objects instead of long positional lists, one shared implementation instead of two copies of an algorithm.
- Never add an import that creates a cycle or breaks a documented layer rule. If the design seems to need one, stop and propose an alternative (move the code, invert the dependency, or raise an architecture decision).
- If the repo has architecture tests or lint rules for boundaries, run them before calling the work done.

---

## D. Govern

1. **Automate the rules.** For each important rule (no cycles, layer direction, distance threshold, complexity threshold) propose a fitness function in the project's stack. The `architecture-characteristics` skill's fitness-functions reference lists tools per ecosystem; the bundled script can also run in CI with `--fail-on-cycles`.
2. **Ratchet, don't break.** Start thresholds at today's values and tighten over time.
3. **Checklists for what can't be automated.** Use the guidance and starter checklists in [references/checklists.md](references/checklists.md): small, unordered, error-prone items only; remove anything a tool can check.
4. Explain each rule to the team and link it to its reason (an ADR if one exists) before it can fail a build.
