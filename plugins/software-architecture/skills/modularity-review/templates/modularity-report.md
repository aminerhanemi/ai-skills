# Modularity review: <system or repository>

Reviewed: <date> · Scope: <folders, commit> · Module unit: <e.g. top-level folders under src/>
Intended rules: <layer rule, module boundaries, from docs or ADRs; "none documented">

## Summary
<Two or three sentences: overall health, the one or two findings that matter most.>

## Module map
<Output of scripts/module_graph.py, trimmed to the modules that matter.>

| Module | Files | Lines | Ca | Ce | I | A | D | Zone |
|---|---|---|---|---|---|---|---|---|

## Findings
| # | Finding | Kind | Where (file:line) | Risk | Smallest fix | Guard (fitness function) |
|---|---|---|---|---|---|---|
| 1 | <e.g. cycle between orders and billing> | Cycle | <file:line of each edge> | High | <move shared type to a lower module> | <fail build on cycles> |
| 2 | | Rule violation / Zone of pain / Connascence / Cohesion / Complexity | | | | |

## What is healthy
<Boundaries that hold, guards already in place. Keep it short but don't skip it: it tells the team what to protect.>

## Suggested fitness functions
- <rule> → <tool or script, where it runs>

## Open questions
- [ ] <question> (ask: <who>)
