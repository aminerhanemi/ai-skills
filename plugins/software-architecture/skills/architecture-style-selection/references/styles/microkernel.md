# Microkernel (plug-in)

**Shape:** a **core system** with the minimum behavior needed to run, plus **plug-ins** that add or vary behavior. Usually one deployable (plug-ins can be compiled in, loaded at runtime, or even remote). Partitioned by domain and technically.

**Key ideas**
- The core holds the general flow; plug-ins hold variations, special cases and extensions. Typical sign: a core full of `if region == ...` or `switch(customer)` that should become plug-ins.
- Plug-ins are independent of each other: they depend on the core's contracts, never on other plug-ins.
- A **registry** tells the core which plug-ins exist, what they do and how to reach them.
- **Contracts** define what goes into and out of a plug-in (interfaces, data formats). Third-party plug-ins get an adapter so the core keeps one contract.

**Fits when:** the domain has lots of variation (per customer, region, product, rule set, file format): tax and insurance rules, claims processing, IDEs and editors, browsers with extensions, products sold to many clients with customizations. Also when features must be added or removed without touching the core.

**Avoid when:** the system needs high scalability, elasticity or fault tolerance on its own (it's a monolith; the core is a bottleneck), or there's little real variation (plug-in machinery becomes overhead).

**Typical violations to look for in review**
- Plug-ins importing or calling other plug-ins.
- Variation logic creeping back into the core.
- Plug-ins reading the core's database tables directly instead of receiving data through the contract (each plug-in should own any data it needs).
- Contracts changed without versioning, breaking older plug-ins.

**Fitness functions:** rule that no plug-in depends on another; contract tests every plug-in must pass; a check that the core has no plug-in-specific branches.

**Ratings (1–5):** deployability 3, elasticity 1, evolutionary 3, fault tolerance 1, modularity 3, cost 5, performance 3, reliability 3, scalability 1, simplicity 4, testability 3.
