# Top-level partitioning: domain vs technical

The top-level partitioning is how the codebase is divided at its first level. It defines the architecture's basic shape and is expensive to change later.

## Technical partitioning
Top-level components are technical capabilities: presentation, business rules, services, persistence (the layered / MVC shape), or other technical splits such as "common behavior" vs "local customization".

**Advantages**
- Easy to understand; matches what most developers already know.
- Code of one kind is easy to find (all database code in one place).
- Clear separation of technical concerns: a change in persistence only touches the layers next to it.

**Disadvantages**
- Every business workflow is smeared across all layers; most changes touch most components.
- Higher global coupling: shared layers (or a shared "common" component) affect everything.
- Domain concepts get duplicated across layers.
- Data tends to end up in one shared database, which makes a later move to services hard.
- Encourages teams split by skill (UI team, backend team, database team), with hand-offs for every feature.

## Domain partitioning
Top-level components are business capabilities or workflows (`catalog`, `checkout`, `payments`). Each can have internal layers or other substructure.

**Advantages**
- Modeled on how the business works, so a change request usually lands in one component.
- Supports cross-functional teams that own a domain end to end.
- Matches the modular monolith, service-based and microservices styles; components can be extracted into services later.
- Messages and calls between components follow the business flow.
- Data can be separated per domain early, which keeps the distributed option open.

**Disadvantages**
- Cross-cutting behavior (customization, auditing, shared rules) can appear in several components; it needs deliberate shared libraries or plug-in points.
- Less familiar to teams used to layers; boundaries need discipline (and fitness functions) to hold.

## Choosing
| Situation | Leaning |
|---|---|
| Long-lived product, growing feature set, several teams | Domain |
| Might become distributed one day | Domain |
| Small, short-lived, mostly create/read/update/delete over tables | Technical (or a scaffolding framework) |
| Team organized by technical skill and staying that way | Technical, or plan the team change first |
| Heavy cross-cutting customization (per tenant, per location) | Domain at the top, with a plug-in or customization mechanism inside, rather than a top-level "customization" layer |

Industry practice has moved toward domain partitioning for both monoliths and distributed systems, but neither is right by default. Record the decision and the reason.

## Conway's law
Organizations produce designs that copy their communication structures. A technical partitioning tends to follow (and reinforce) teams split by skill; a domain partitioning needs teams aligned to domains. The **inverse Conway maneuver** changes team structure on purpose to get the architecture you want.

## Signs in a codebase
- Top-level folders named `controllers`, `services`, `repositories`, `models`, `views` → technical.
- Top-level folders named after business capabilities → domain.
- Both at the top level → mixed; usually a technical skeleton with a few domains carved out. Decide which way it should evolve.
