---
name: component-design
description: Identify and refine a system's top-level components (the building blocks above classes and functions): choose domain or technical partitioning, discover components from requirements with actor/actions, workflow or event storming, assign responsibilities, size them, avoid the entity trap, and decide whether one deployable is enough. Use when designing a new system or major feature, restructuring a codebase, planning a monolith split, reviewing whether a folder or package structure matches the domain, or before generating the skeleton of a project. Language agnostic.
---

# Component design

A **component** is a physical grouping of modules with a clear responsibility: a folder or package with a public surface, a library, a layer, or a deployable service. Components are the smallest unit the architecture talks about; what's inside them (classes, functions) belongs to the developers who build them.

Two principles guide everything here:
- **Iterate.** The first component list is a draft. Requirements, characteristics and implementation will reshape it. Don't hunt for the one true design; several will work. Pick the one with the least worst trade-offs.
- **Collaborate.** Design components with the people who will build them. Treat developers' feedback as input, not resistance.

## Inputs
- Requirements, user stories or a feature list (and the roles that use the system).
- The architecture characteristics, ideally `docs/architecture/characteristics.md` from the `architecture-characteristics` skill. If missing, gather at least the top 3 and whether parts of the system need different ones.
- For an existing codebase: its folder structure and, if useful, the dependency map from the `modularity-review` skill's script.

## Step 1 — Choose the top-level partitioning
This is the first and most structural decision. See [references/partitioning.md](references/partitioning.md).
- **Domain partitioning**: top-level components are business capabilities or workflows (`checkout`, `catalog`, `shipping`); each may have its own internal layers. Matches how change usually arrives, enables cross-functional teams, and splits cleanly into services later.
- **Technical partitioning**: top-level components are technical capabilities (`ui`, `services`, `persistence`) or other cross-cutting concerns (`common` vs `local customization`). Easy to understand and find code by kind, but every feature touches every layer and data tends to be shared.

Default to **domain** for long-lived products, systems expected to grow, or anything that may become distributed. Technical partitioning is reasonable for small, short-lived or CRUD-heavy applications, or when the team is organized by technical skill and will stay that way. Record the choice and why (an ADR if the `architecture-decision-records` skill is available).

Remember Conway's law: the structure will mirror how the teams communicate. If you want domain components, teams organized by domain make them stick.

## Step 2 — Discover candidate components
Pick the technique that fits the team and the system ([references/discovery-techniques.md](references/discovery-techniques.md)):

| Technique | Best when |
|---|---|
| **Actor/actions** | Clear user roles; a good general default. List each role (include **System** for things the application starts itself, such as scheduled jobs or follow-up processing) and the actions each performs; group related actions into components |
| **Workflow** | Process-heavy domains without a commitment to messaging; model the main workflows step by step and build components around the activities |
| **Event storming** | Event-driven or microservices designs (DDD); list the domain events, then the commands and handlers around them; components form around the events they own |

Name components after **what they do** (`BidCapture`, `InvoiceGeneration`), not after the data they touch.

### Avoid the entity trap
If the candidate list reads like the database tables with a suffix (`CustomerManager`, `OrderManager`, `ProductManager`), you have mapped entities, not behavior. Such components are too coarse, say nothing about workflows, and grow into everything-buckets. If the application really is only create/read/update/delete over tables, a scaffolding framework may serve better than a custom architecture; say so. Otherwise, go back to roles and workflows.

## Step 3 — Assign requirements to components
Map each requirement or story to the component that owns it. Watch for:
- A requirement that needs many components: missing component, or boundaries in the wrong place.
- A component that owns most requirements: too coarse; split along workflows.
- A component that owns almost nothing: too fine; merge it into its main collaborator.

The mapping doesn't need to be exact; it's a coarse substrate for later design.

## Step 4 — Check roles and responsibilities
For each component write one sentence of responsibility and list which roles use it. If the sentence needs "and" twice, or the component serves unrelated roles, consider splitting. If two components' sentences overlap, merge or sharpen them.

## Step 5 — Apply the architecture characteristics
Components with the same function can need different characteristics: the many-users part needs scalability and elasticity, the admin part needs reliability, the payment part needs isolation for security. **Split components whose parts need different operational characteristics**, even when the function looks the same, so each can be built, scaled and deployed for its own needs.

## Step 6 — Size the components (granularity)
- Too fine: many components must talk to each other to complete one action (chatty, hard to follow, slow if distributed).
- Too coarse: high internal coupling, hard to test, deploy or assign to a team.
Use the requirement mapping and the expected communication between components to find the middle. Prefer starting coarser and splitting when evidence appears; merging distributed services later is expensive.

## Step 7 — Decide: one deployable or several?
Group the components by the characteristics they need. If they all share **one set** of operational characteristics, one deployable unit (a monolith, ideally a modular one) is simplest. If groups need **different** characteristics (scale, availability, security isolation), each group is a candidate **architecture quantum**, which points toward a distributed or hybrid style. Hand this result to the `architecture-style-selection` skill.

## Step 8 — Restructure with feedback
Share the draft with developers, then revisit after the first real implementation work, after new requirements, and when the modularity review shows cycles or zone-of-pain components.

## Output
Write the result with [templates/component-map.md](templates/component-map.md) (default location `docs/architecture/components.md`, if the user wants it in the repo). Offer a component diagram (the `architecture-diagrams` skill can draw it).

---

## Reviewing an existing structure
1. List the top-level folders or packages and classify the partitioning (domain, technical or mixed). Mixed is common; say which parts are which.
2. Trace two or three real workflows (e.g. "place an order") through the code. If each touches most top-level folders, the domain is smeared across technical layers; note the cost.
3. Look for the entity trap (`*Manager`, `*Service` per table), everything-buckets (`common`, `shared`, `utils`, `core` that keep growing) and components that need different characteristics but are deployed and scaled together.
4. Recommend changes in small, safe steps: introduce a domain folder for the next feature, move one workflow at a time, extract shared code into a component with a clear owner. Review is read-only unless the user asks for changes.

## While generating code
- Place new code in the component that owns the workflow; create a new component only when Step 4's responsibility test says so, and say why.
- When scaffolding a new project, create the top-level structure from the component map (domain folders first, layers inside them if needed), not from framework defaults alone.
- Don't create one component per entity.
