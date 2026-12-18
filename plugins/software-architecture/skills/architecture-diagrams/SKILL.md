---
name: architecture-diagrams
description: Draw, review and present architecture diagrams as code (Mermaid, PlantUML/C4, Structurizr) using C4 levels (context, container, component), deployment, workflow and quanta views, with clear titles, labels, keys, line conventions (solid = synchronous, dashed = asynchronous) and meaningful color. Use when asked to diagram or visualize a system's architecture, document components or services, show how a request flows, draw the result of a design or style decision, review an existing diagram, or prepare an architecture presentation. Language agnostic.
---

# Architecture diagrams

A diagram earns its place when it builds a **shared understanding** of the structure. A diagram that can be misread is worse than none. Prefer diagrams as code: they live in the repository, change in pull requests with the code they describe, and render on GitHub and in most docs tools.

## Start low-fidelity
Early in design, sketch quickly (text, a whiteboard, a rough Mermaid block) and throw versions away freely. The more effort a diagram takes, the more people defend it against better ideas. Polish only once the design has settled.

## Pick the views
Draw the fewest views that answer the audience's questions. Each view answers one question; one diagram rarely answers all of them.

| View | Answers | Audience | Notation |
|---|---|---|---|
| **System context** (C4 level 1) | What is the system, who uses it, what does it depend on? | Everyone, including business | C4 context |
| **Containers** (C4 level 2) | What are the deployable/runnable units and data stores, and how do they talk? | Architects, developers, operations | C4 container |
| **Components** (C4 level 3) | What are the main components inside one container and their dependencies? | Developers of that container | C4 component |
| **Code** (C4 level 4) | Class or module structure of one component | Rarely needed; generate it from code if at all | UML class |
| **Workflow / dynamic** | How does one request or business process move through the parts, in order, sync or async? | Developers, reviewers | Sequence diagram or numbered flow |
| **Deployment** | Where does each container run, how many instances, which network zones? | Operations, security | Deployment diagram |
| **Quanta** | Which parts deploy and scale independently, with which characteristics? | Architects | Container view with quantum boundaries |
| **Risk overlay** | Where are the risks? | Risk storming participants | Any of the above with risk annotations |

C4 fits monoliths very well; for highly distributed systems the container view often carries most of the value, with workflow views for the important flows. Use UML sequence and class diagrams where they help; skip the rest of UML. Enterprise-wide modeling may call for ArchiMate.

## Conventions (apply to every diagram)
- **Title** on every diagram: what it shows and its scope ("Containers: Orders platform, December 2026").
- **Every element labeled**: name, and for containers the technology ("Orders API — Kotlin, Spring").
- **Every line labeled** with what flows ("places order", "OrderPlaced event"), and an arrow for direction.
- **Solid line = synchronous, dashed line = asynchronous.** It's one of the few conventions people already share; keep it.
- **Shapes mean something and the same thing everywhere**: e.g. a box for a deployable unit, a cylinder for a data store, a person shape for users, a dashed boundary for containership or a quantum.
- **Color only with meaning** (e.g. one color per team or quantum, external systems in grey), never as the only signal: pair it with labels or line styles so print and color-blind readers get it.
- **A key (legend)** whenever any shape, line style or color could be ambiguous.
- **Thick enough lines**, no crossing spaghetti: split into two diagrams rather than cram one.
- Show **external systems** at the edge, and annotate their **SLA** when availability matters.

Full syntax examples and a reusable legend are in [references/diagrams-as-code.md](references/diagrams-as-code.md).

## Choosing the notation
- **Mermaid** (default): renders natively on GitHub and in many docs tools; use flowcharts with the conventions above for context, container and component views, and `sequenceDiagram` for workflows. Mermaid's dedicated C4 syntax is still limited; flowcharts are more reliable.
- **PlantUML with C4-PlantUML**: richer C4 shapes and automatic legends; needs a renderer in CI or the docs site.
- **Structurizr DSL**: one model, many views generated consistently; best when the team maintains several C4 views over time.
Follow the repo's existing choice if there is one.

## Workflow
1. **Inputs**: component map, style decision, characteristics (quanta), ADRs, or the code itself (deployment files, service folders, client calls, queues).
2. **Choose views** for the audience (table above). Default set for a repository: context, containers, and one workflow per critical business process.
3. **Draft** in the chosen notation with all conventions applied. Add the legend.
4. **Check** with the review checklist below. Render it if you can (a Mermaid preview, or ask the user) and look at it: overlapping labels and crossing lines aren't visible in the source.
5. **Place** diagrams next to what they describe (`docs/architecture/diagrams/` or inside the relevant doc or ADR), and link them from the README.

## Deriving diagrams from code
- **Containers**: deployment manifests (Dockerfiles, compose, Kubernetes, serverless config, app store configs), separate build artifacts, databases in config.
- **Links**: HTTP clients and base URLs, gRPC stubs, message producers/consumers and topic names, shared database connection strings (a shared database is a link too: draw it).
- **Components**: top-level modules or packages; the `modularity-review` skill's `module_graph.py --edges` prints the dependency edges to draw.
Mark anything inferred with a `?` in the label or a note, and ask the user to confirm.

## Review checklist
- [ ] Title and scope present; date or version if it will age.
- [ ] Every element and line labeled; directions shown.
- [ ] Sync/async distinguished (solid/dashed).
- [ ] Legend present if anything could be read two ways.
- [ ] One level of abstraction per diagram (no classes next to whole systems).
- [ ] External dependencies shown at the edge.
- [ ] Matches the code and ADRs (drift is a finding).
- [ ] Readable without the author in the room.

## Presenting architecture
See [references/presenting.md](references/presenting.md): build diagrams up incrementally, keep slides as visual support (you tell the story), and distinguish a live presentation from an infodeck that people read alone.
