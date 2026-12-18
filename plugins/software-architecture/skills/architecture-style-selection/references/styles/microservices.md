# Microservices

**Shape:** many separately deployed services, each modeling one **bounded context** (a business capability or workflow) and **owning its data**. Highly distributed, partitioned by domain; each service can be its own quantum with its own characteristics.

**Key ideas**
- **Bounded context:** everything a service needs (code, schema, data) lives inside it; others see only its API or events. Prefer **duplication over coupling**: two services may each have their own `Customer` model.
- **Granularity:** "micro" is a label, not a size target. The most common mistake is services that are too small and must constantly call each other. Use three guides: *purpose* (one cohesive business behavior), *transactions* (entities that must change together belong together), *choreography* (services that chat too much to do useful work should merge). Iterate.
- **Data isolation:** no shared database. Pick storage per service; keep a single source of truth per fact; replicate read-only data via events or caching as needed.
- **API layer:** a gateway for routing and cross-cutting concerns only; no business logic or orchestration there.
- **Operational reuse:** shared operational concerns (logging, monitoring, circuit breaking, auth) go into a **sidecar** per service, managed together as a **service mesh**, instead of shared libraries that couple releases.
- **Frontends:** a monolithic UI over many services, or micro-frontends that mirror service boundaries.
- **Communication:** prefer protocol-aware, heterogeneous interoperability; sync calls for queries that need an answer, async events for notifications and decoupling.
- **Choreography vs orchestration:** choreography (services react to each other's events) keeps services independent but scatters workflow state and error handling; orchestration (a workflow service per business process) centralizes state and error handling but couples. Many systems use orchestration for complex workflows only.
- **Transactions:** avoid needing transactions across services; if a workflow truly must be all-or-nothing across several services, the boundaries are probably wrong. As a last resort, use a **saga** with compensating actions, accepting the complexity.

**Fits when:** many independent business workflows, several autonomous teams, high deployability and evolvability, different parts needing different scale and availability, mature DevOps (automation, observability, on-call).

**Avoid when:** small team or system, tightly interconnected domain, strict cross-domain consistency, tight budget, low operations maturity, or high raw performance needs (many network hops). Service-based is often the better first step.

**Typical violations to look for in review**
- Services reading another service's tables (shared database).
- Long synchronous call chains (A → B → C → D) for one user request: a distributed monolith.
- Shared domain libraries forcing lock-step releases.
- Business logic in the gateway; workflows coordinated in the UI.
- Cross-service transactions handled ad hoc without compensation.

**Fitness functions:** each service deployable alone in CI; no cross-service database access; maximum synchronous call depth; contract tests for APIs and events; tracing coverage.

**Ratings (1–5):** deployability 4, elasticity 5, evolutionary 5, fault tolerance 4, modularity 5, cost 1, performance 2, reliability 4, scalability 5, simplicity 1, testability 4.
