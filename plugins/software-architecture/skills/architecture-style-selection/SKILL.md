---
name: architecture-style-selection
description: Choose, justify, review or follow an architecture style (layered, modular monolith, pipeline, microkernel, service-based, event-driven, space-based, service-oriented, microservices, or a hybrid). Use when deciding how a new system or major part should be structured, when asked "monolith or microservices?", when deciding where data lives and whether services talk synchronously or asynchronously, when reviewing whether a codebase follows its intended style, or when generating code that must respect a style's rules. Language agnostic.
---

# Architecture style selection

There is no best style, only the one with the **least worst trade-offs** for this system, this team and this organization, today. Styles also go in and out of fashion; choose from the needs, not from what's popular.

A style decision answers three questions:
1. **Monolith or distributed?**
2. **Where does data live?**
3. **How do parts communicate: synchronously or asynchronously?**

## Inputs
Gather these before comparing styles. Missing ones become questions, not guesses.
- **Architecture characteristics**: the top 3, and whether parts of the system need different ones (architecture quanta). Ideally `docs/architecture/characteristics.md` from the `architecture-characteristics` skill.
- **Components**: the candidate components and their groupings, ideally from the `component-design` skill.
- **Domain shape**: is the domain tightly interconnected (long multi-step forms, shared rules everywhere) or made of independent workflows?
- **Data**: existing databases that must be kept, data shared across domains, consistency needs (must a business operation be all-or-nothing?).
- **Organization and team**: budget, deadline, team size and experience with distributed systems, DevOps and automation maturity, operations support, how teams are organized, plans such as mergers or a cloud move.

## Step 1 — Monolith or distributed
- **One set of operational characteristics** for the whole system (one quantum) → a **monolith** is the default. It is simpler, cheaper, easier to test and transactionally consistent. Choose among layered, modular monolith, pipeline and microkernel.
- **Different parts need different characteristics** (different scale, availability, elasticity or security isolation) → a **distributed** style is likely needed. Choose among service-based, event-driven, space-based, microservices, (service-oriented only for legacy context).
- Other reasons to go distributed even with one quantum: independent deployment for many teams, very different change rates, regulatory isolation. Weigh them against the costs of distribution in [references/distributed-fallacies.md](references/distributed-fallacies.md). Never go distributed "to be modern".

## Step 2 — Shortlist with the ratings
Compare candidate styles on the top characteristics with [references/ratings.md](references/ratings.md), or run:

```bash
python3 scripts/rank_styles.py --top elasticity,performance,fault-tolerance [--also cost,simplicity] [--monolith-only | --distributed-only]
```

It prints each style's rating on the chosen characteristics, a score, and **red flags** (a style rated 1 star on one of your top characteristics). Treat the ratings as a starting point for discussion: they describe each style's natural tendencies, and good design can compensate for a weakness at a cost.

## Step 3 — Check domain/architecture fit
Some domains have the same shape as a style; use that ([references/styles/](references/styles/) has one file per style with "fits when" and "avoid when"):
- Lots of per-customer, per-region or per-product variation → **microkernel** (variations as plug-ins).
- Data flows through ordered transformation steps (ETL, media processing, compilers) → **pipeline**.
- Reactions to things that happen, fan-out to many consumers, high responsiveness → **event-driven**.
- Huge, unpredictable bursts of concurrent users on shared data → **space-based**.
- A handful of coarse business domains, one shared database, a pragmatic team → **service-based**.
- Many independent workflows, teams owning them end to end, high deployability needs → **microservices**.
- A tightly interconnected domain (each step depends on the context of the previous ones) fits **poorly** with fine-grained distribution; prefer a modular monolith or service-based.

Read the reference file for each shortlisted style before recommending it.

## Step 4 — Decide where data lives
- Monolith: usually one database; in a modular monolith, separate tables or schemas per domain so the system can be split later.
- Service-based: often one shared database, possibly split per domain later; keeps normal (all-or-nothing) transactions inside a service.
- Microservices: each service owns its data; nobody else reads its tables. Cross-service consistency becomes eventual, coordinated with sagas.
- Event-driven and space-based: state is owned per processor or held in replicated in-memory caches, written to the database asynchronously.
List which component owns which data and how data flows in each main workflow.

## Step 5 — Decide communication
**Synchronous by default, asynchronous when needed.** Synchronous calls are easier to build, test and debug. Use asynchronous messaging when:
- the receiver is slower or less scalable than the sender (a queue buffers the difference),
- the caller doesn't need the result to continue,
- many consumers react to the same thing,
- availability of one part must not depend on another.
Mark every important link as sync or async and say why.

## Step 6 — Consider hybrids
Real systems often combine styles: microservices with event-driven communication, a microkernel core inside a service, a pipeline inside an event processor, a modular monolith with one part extracted as a service for its different characteristics. Name the hybrid explicitly and state which style governs which part.

## Step 7 — Record and protect the decision
- Write an **ADR** (use the `architecture-decision-records` skill if available) with the alternatives considered and the trade-offs accepted.
- Write down the **style's rules** that code must follow (from the style's reference file) and propose a **fitness function** for each important one (layer direction, no shared tables between services, no synchronous call chains longer than N, plug-ins never depend on each other…).
- Use [templates/style-decision.md](templates/style-decision.md) for the write-up. Offer a diagram via the `architecture-diagrams` skill.

## Distributed? Check the fallacies
For any distributed option, go through [references/distributed-fallacies.md](references/distributed-fallacies.md) and state how the design handles unreliable networks, latency, bandwidth, security, changing topology, several administrators, transport cost, mixed technologies, distributed logging, transactions and contract versioning. If the team can't afford those answers, prefer a monolith or service-based.

---

## Review: does the code follow its style?
1. Identify the **intended** style (ADRs, docs) and the **actual** one from the code: deployment units, databases, how components call each other.
2. Load the style's reference file and check its **typical violations** (layer skipping, architecture sinkhole, plug-ins calling each other, services sharing tables, chatty synchronous chains, shared libraries that force lock-step releases, an orchestration engine full of business logic…).
3. Check the style still fits the current characteristics: has the system outgrown it (e.g. a layered monolith that now needs independent scaling of one part)?
4. Report as a table: rule → evidence (file, config) → status (respected / violated / drifted) → risk → smallest fix and fitness function. Review is read-only unless the user asks for changes.

## While generating code
- Find the style (docs, ADRs, structure) before adding code, and follow its rules from the reference file.
- Don't introduce a new communication style (a queue, a new service, a direct database read across services) without saying so and why.
- If a feature seems to need breaking a style rule, stop and propose options instead of breaking it quietly.
