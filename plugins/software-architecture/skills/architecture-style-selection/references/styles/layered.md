# Layered (n-tier)

**Shape:** one deployable, code split into horizontal technical layers, typically presentation → business → persistence → database. Each layer has one technical job. Monolithic, technically partitioned, one quantum.

**Key ideas**
- **Closed layers:** a request must pass through each layer in turn; a layer only knows the one directly below. This gives *layers of isolation*: replacing one layer's technology touches only its neighbors.
- **Open layers:** a layer that others may skip (e.g. a shared services layer the business layer calls directly). Mark which layers are open and why; undocumented skipping erodes the isolation.
- A new shared layer (for common business services) can enforce that presentation code can't reach those services.

**Fits when:** small or simple applications and websites, tight budget and deadline, a team that knows MVC-style layering, or as a starting point while the right style is still unclear (keep reuse and inheritance shallow so a later move is possible).

**Avoid when:** the system is large or growing (maintainability, testability, deployability degrade), parts need independent scaling or high fault tolerance, or many teams must release independently.

**Typical violations to look for in review**
- Presentation code calling persistence or the database directly (skipping closed layers).
- **Architecture sinkhole:** requests pass through layers that do nothing but forward them. Some is normal; if most requests (say 80%) are pure pass-through, the style doesn't fit the domain, or those layers should be open.
- Business rules leaking into controllers or SQL.
- One feature changing every layer every time (expected, but if it hurts, consider domain partitioning: modular monolith).

**Fitness functions:** layer-dependency rules (ArchUnit, NetArchTest, ESLint `no-restricted-imports`, import-linter, Deptrac); a test or metric that tracks the share of pass-through handlers.

**Ratings (1–5):** deployability 1, elasticity 1, evolutionary 1, fault tolerance 1, modularity 1, cost 5 (cheap), performance 2, reliability 3, scalability 1, simplicity 5, testability 2.
