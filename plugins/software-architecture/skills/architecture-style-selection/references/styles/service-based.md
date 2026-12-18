# Service-based

**Shape:** a separately deployed user interface, a small number (typically about 4 to 12) of separately deployed, **coarse-grained domain services**, and usually **one shared database**. A distributed macro-layered style, partitioned by domain.

**Key ideas**
- Each domain service covers a whole domain (`orders`, `claims`, `shipping`), has an API facade that orchestrates the request internally, and inside is layered or split into sub-domains.
- Because a business request usually stays inside one service, it keeps **normal database transactions** (commit and rollback) — the main advantage over finer-grained styles.
- Variants: one UI or one UI per domain; one shared database or a database per domain (or per group); an API gateway or not. Only replicate services that need it.
- When sharing a database, avoid one giant shared data-access library that every service must redeploy for any table change: split shared database objects by domain so a table change affects only its services.

**Fits when:** you need some distribution (deployability, fault tolerance, independent teams per domain, different scale for one domain) without the cost and complexity of microservices; domain-driven design with a moderate number of domains; migrating a monolith step by step. One of the most pragmatic styles.

**Avoid when:** the system needs extreme elasticity or very fine-grained, independent scaling, or dozens of teams releasing independently (→ microservices or event-driven).

**Typical violations to look for in review**
- Domain services calling each other synchronously for most requests (the boundaries are wrong, or it's becoming a distributed monolith).
- Every schema change forcing all services to redeploy.
- Business transactions orchestrated across services in the UI or gateway (needs sagas; prefer redrawing boundaries).

**Fitness functions:** count of service-to-service calls per request; rule that each service touches only its domain's tables; independent deployment of each service in CI.

**Ratings (1–5):** deployability 4, elasticity 2, evolutionary 3, fault tolerance 4, modularity 4, cost 4, performance 3, reliability 4, scalability 3, simplicity 3, testability 4.
