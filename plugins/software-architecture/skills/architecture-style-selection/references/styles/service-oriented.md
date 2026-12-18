# Service-oriented (orchestration-driven, enterprise SOA)

**Shape:** a layered taxonomy of services coordinated by a central **orchestration engine** (often an enterprise service bus): business services (abstract entry points), enterprise services (reusable, fine-grained building blocks meant to be shared company-wide), application services (one-off, single-application), infrastructure services (logging, monitoring, security). Technically partitioned; despite many services, it behaves as one quantum because everything goes through the shared engine and database.

**Why it matters today:** you'll mostly meet it in existing enterprises. Its core idea, **maximum reuse** of shared enterprise services, created heavy coupling: a change to a shared `Customer` service ripples through every user, every domain's needs pile into one shared model, and the central engine and its team become a bottleneck for every change. Modern styles (microservices) were largely a reaction: prefer duplication over coupling, and bounded contexts over a canonical enterprise model.

**Fits when:** rarely chosen for new systems. Relevant when integrating with or migrating away from an existing service bus, or when heavy integration of many legacy systems with central governance is a hard requirement.

**Avoid when:** you need deployability, evolvability, testability or simplicity.

**Typical violations / smells**
- Business logic inside the orchestration engine or bus.
- "Enterprise" services with a canonical model everyone must change together.
- Every change needing coordination across several teams and the integration team.

**Migration advice:** carve domains out of the shared services (strangler approach), give each its own data, and move workflow logic from the engine into the owning domain.

**Ratings (1–5):** deployability 1, elasticity 3, evolutionary 1, fault tolerance 3, modularity 3, cost 1, performance 2, reliability 2, scalability 4, simplicity 1, testability 1.
