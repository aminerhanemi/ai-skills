# Techniques for discovering components

None is better in general; pick what fits the team's process and the target architecture.

## Actor/actions
1. List the **actors**: every role that uses the system, plus **System** for things the application does on its own (scheduled jobs, reactions to events, follow-ups after a workflow ends).
2. For each actor, list the **actions** they perform, as verbs: "place a bid", "approve an invoice", "send reminders".
3. Group actions that work on the same data and change for the same reasons into components. Name each by its behavior.
4. Draw who calls whom and what information flows between components.

Works for any architecture, monolithic or distributed. A good default when roles are clear.

**Example (generic, a library loan system)**
| Actor | Actions |
|---|---|
| Member | search catalog, reserve a book, renew a loan |
| Librarian | check out, check in, add a book |
| System | send due-date reminders, charge late fees, release expired reservations |

Candidate components: `CatalogSearch`, `Reservations`, `Loans` (check out, check in, renew), `Inventory` (add books), `Reminders`, `Fees`. Note that the System actions become their own components rather than hiding inside `Loans`.

## Workflow
1. List the key roles.
2. For each, walk through the main workflows step by step ("from the moment a customer starts checkout until the parcel ships").
3. Build components around the activities in those workflows; shared steps become shared components only if they truly behave the same.

Good when the domain is process-heavy and the team isn't committed to messaging.

## Event storming
1. With domain experts, write every **domain event** (something that happened, in past tense: `OrderPlaced`, `PaymentFailed`, `BookReturned`) on a timeline.
2. Add the **commands** that cause them and the **actors** or policies that issue those commands.
3. Find clusters of events and commands around the same data and rules; each cluster is a candidate component (or bounded context).
4. The events between clusters become the messages of the architecture.

Fits event-driven and microservices architectures and teams using domain-driven design, because it designs the messages at the same time as the components.

## The entity trap (anti-pattern)
Starting from the data model and creating one component per entity (`CustomerManager`, `OrderManager`). Symptoms:
- Component names are table names plus `Manager`, `Service` or `Handler`.
- Every workflow needs several of them; none owns a workflow end to end.
- Components keep growing because everything about an entity lands there.

The database relationships are not the workflows. Go back to actors, actions and workflows. If the system truly is just forms over tables, consider a framework that generates them instead of designing an architecture.

## Granularity heuristics
- One component per business capability or workflow cluster, not per entity or per screen.
- If completing one user action needs more than three or four components to talk to each other, the split is probably too fine.
- If one component owns most of the requirements, or most of the team works in it, it's too coarse.
- Parts with different operational characteristics (scale, availability, security) are separate components even if they do similar work.
