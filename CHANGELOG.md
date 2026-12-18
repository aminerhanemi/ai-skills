# Changelog

## software-architecture 0.7.0 (2026-12-18)

New skill `architecture-diagrams` (from chapter 21):

- Views and when to use them: C4 context, containers, components, workflow/sequence, deployment, quanta, risk overlay.
- Conventions: titles, labels on every element and line, solid = synchronous / dashed = asynchronous, consistent shapes, meaningful color with a key.
- Notation choice (Mermaid by default, C4-PlantUML, Structurizr DSL) with tested, rendering examples and a legend block.
- Deriving diagrams from code, review checklist, and presenting architecture (presentations vs infodecks, incremental builds).

## software-architecture 0.6.0 (2026-12-18)

New skill `architecture-risk-assessment` (from chapter 20):

- Risk matrix (impact × likelihood, 1–9; impact first; unknown technology = 9).
- Risk assessments by area and criterion, with totals, filtering and unambiguous trend (`4 → 6`), labelled for print and color blindness.
- Risk storming: individual identification, consensus (disagreements and single-rater risks first), mitigation with cost options; facilitation guide and mitigation patterns.
- Modes: first-pass analysis alone, session preparation, tracking over time, story delivery risk.
- `scripts/risk.py`: `assess` (grid, totals, trend vs a previous CSV) and `storm` (consolidation agenda).
- Assessment template.

## software-architecture 0.5.0 (2026-12-18)

New skill `architecture-decision-records` (from chapter 19):

- When a decision is architecturally significant (structure, characteristics, dependencies, interfaces, construction techniques).
- The three traps: covering your assets, groundhog day, email-driven architecture.
- ADR template: title, status, context, decision ("We will"), consequences, compliance, notes.
- Status flow (proposed, accepted, superseded, request for comments with deadline) and self-approval criteria.
- Modes: record a decision, document an existing architecture, review ADRs, respect ADRs while coding, communicate a decision.
- `scripts/adr.py`: new, supersede (links both ways), status, list, index, lint (CI-friendly).

## software-architecture 0.4.0 (2026-12-18)

New skill `architecture-style-selection` (from chapters 9–18):

- Procedure: monolith or distributed (from architecture quanta), shortlist with ratings, domain/architecture fit, data placement, sync by default and async when needed, hybrids, ADR and fitness functions.
- One reference file per style (layered, modular monolith, pipeline, microkernel, service-based, event-driven, space-based, service-oriented, microservices) with fit, avoid-when, review checks and fitness functions.
- Ratings matrix with characteristic mapping, and the costs of going distributed (eight fallacies, logging, transactions, contracts).
- `scripts/rank_styles.py`: ranks styles against your top characteristics and flags 1-star ratings.
- Review mode (does the code follow its style?) and guidance while generating code.
- Style decision template.

## software-architecture 0.3.0 (2026-12-18)

New skill `component-design` (from chapter 8):

- Choose domain or technical top-level partitioning, with trade-offs and Conway's law.
- Discover components with actor/actions, workflow or event storming; avoid the entity trap.
- Assign requirements, check responsibilities, split by differing architecture characteristics, size components, and decide between one deployable and several.
- Review mode for existing folder structures and guidance while generating code.
- Component map template.

## software-architecture 0.2.0 (2026-12-18)

New skill `modularity-review` (from chapters 3, 6 and 22):

- Modes: codebase review, pull request review, guidance while coding, governance.
- `scripts/module_graph.py`: dependency graph and Ca/Ce/I/A/D per module, cycles with the import that causes each edge, `--forbid` layer rules and `--fail-on-cycles` for CI. JS/TS, Python, Java/Kotlin, C#, Go; standard library only.
- References: cohesion kinds and metrics, connascence forms with refactorings, checklists (code completion, testing, release).
- Report template.

## software-architecture 0.1.1 (2026-12-18)

`architecture-characteristics`, after a first test on a real mobile app (Expo / React Native, offline, real-time audio):

- **System type first.** Discover and Review now start by identifying the system type (server, client app, real-time/media, pipeline, embedded), which changes which characteristics are likely.
- **Client apps and real-time.** New catalog section (responsiveness, resource efficiency, on-device data durability, offline capability, timing accuracy, platform portability), matching discovery questions and requirement phrases.
- **Review statuses.** Each characteristic is classified as Supported, Unverified, Gap, Drift or Over-built. "Unverified" (structure looks right, never measured) is kept apart from real gaps.
- **Spec vs code drift** is now an explicit review step, and Review reads specs linked from the README.
- **Existing guards.** Reviews list the fitness functions already in place, and the template has a section for them.
- **Review is read-only** unless the user asks for files to be written.
- **Fitness functions.** Client-app checks (frame rate, memory, kill-mid-write, loopback timing, no-network rule), mobile and web tools, an ESLint `no-restricted-imports` layer rule, and guidance for checks that need a real device.

## software-architecture 0.1.0 (2026-12-18)

- First release with the `architecture-characteristics` skill.
