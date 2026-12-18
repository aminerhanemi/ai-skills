# Modular monolith

**Shape:** one deployable and usually one database, but the code is partitioned by **domain** (`orders`, `catalog`, `billing`) instead of by technical layer. Each domain module may have its own internal layers. Modules talk through explicit interfaces, not each other's internals or tables.

**Fits when:** one set of operational characteristics is enough (one quantum), the product is long-lived and growing, several teams or developers work in parallel on different domains, and you want to keep the option of extracting services later without paying for distribution now. A strong default for most new business applications.

**Avoid when:** parts truly need different scale, availability or isolation now (→ service-based or microservices), or the system is tiny and short-lived (a plain layered app is fine).

**Design rules**
- Each module owns its data: separate tables or schemas per domain, no queries across another module's tables.
- Modules expose a small public API (a facade, service interface or published events); everything else is internal.
- No dependency cycles between modules; shared code lives in a small, stable library with an owner.
- Cross-cutting needs (customization, auditing) get an explicit mechanism, not copy-paste in each module.

**Typical violations to look for in review**
- Imports into another module's internals; queries or joins across module tables.
- A growing `shared`/`common` module that every domain depends on.
- Cycles between domain modules.

**Fitness functions:** module boundary rules and cycle checks in CI; a check that each table is accessed by only its owning module.

**Ratings:** not rated in the source; see the note in `ratings.md`.
