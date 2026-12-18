---
name: architecture-characteristics
description: Identify, define, prioritize, scope and govern a system's architecture characteristics ("-ilities" such as scalability, elasticity, availability, security, deployability). Use when starting a new system or feature with structural impact, when turning requirements or business goals into non-functional drivers, when reviewing whether an existing codebase supports the qualities it needs, when writing fitness functions, or before generating code in a repo that has an architecture characteristics file. Works for backend services, mobile, desktop and web apps; language and framework agnostic.
---

# Architecture Characteristics

Architecture characteristics are the qualities a system must have that are **not** its business features: how it must behave (operational), how its code must be organized (structural), and concerns that cut across both. Almost every later architecture decision (style, components, data, communication) is a trade-off among them, so they come first.

Core stance for this skill:
- **Fewer is better.** Every supported characteristic adds design complexity. Aim for the *least worst* architecture, never the "best" or the most generic one.
- **Over-specifying is as harmful as under-specifying.**
- **Measurable or it doesn't count.** Vague words ("fast", "robust") are turned into objective definitions with a measure and a target.
- **Scope matters.** Different deployable parts of a system can need different characteristics.
- **Govern automatically.** Important characteristics get a fitness function, not just a paragraph in a document.

## Pick the mode

| Situation | Mode |
|---|---|
| New system, new major feature, requirements or a product brief in hand | **A. Discover** |
| Existing codebase: "does our architecture fit what we need?", architecture review, PR touching structure | **B. Review** |
| Writing or changing code in a repo that has `docs/architecture/characteristics.md` | **C. Respect while coding** |

---

## A. Discover (from requirements to a short, measurable list)

### Step 1 — Gather inputs
Collect four kinds of input. If any is missing, ask; do not invent numbers.
1. **Description**: the problem the system solves.
2. **Users**: how many, what kinds, where, and *how their traffic is shaped over time*.
3. **Requirements**: the functional asks.
4. **Additional context**: business goals, budget, deadlines, team size and skills, regulations, past incidents, company strategy (mergers, expansion, cost cutting).

Before asking anything, **identify the system type**, because it changes which characteristics are likely:

| System type | Characteristics that usually dominate |
|---|---|
| Server, web backend, distributed services | Scalability, elasticity, availability, fault tolerance, deployability |
| Client app: mobile, desktop, browser-only, offline-first | Responsiveness, resource efficiency (memory, battery, storage, app size), on-device data durability, offline capability, portability across platforms |
| Real-time or media (audio, video, games, trading, control) | Timing accuracy, latency, plus the rows above for where it runs |
| Data pipeline, batch, ML training | Throughput, recoverability (restartable jobs), data integrity, cost |
| Embedded or device firmware | Resource efficiency, robustness, safety, upgradeability |

A system can be several types (a mobile app with a backend). Then each part is a candidate quantum (Step 6).

Useful questions are in [references/discovery-questions.md](references/discovery-questions.md). Ask at most 5 at a time, the ones with the biggest structural consequences first.

### Step 2 — Extract candidates from three sources
Go through every requirement and context line and ask "does this imply a characteristic?". Many lines imply none; that is fine.

- **Explicit**: stated in requirements, often disguised as numbers ("10,000 concurrent users" → scalability; "must respond in under 1s" → performance).
- **From business concerns**: stakeholders speak in business terms ("time to market", "we're acquiring companies"). Translate with [references/domain-translation.md](references/domain-translation.md). A business concern almost always maps to **several** characteristics; mapping it to only one is the most common mistake.
- **Implicit**: never written down but known from the domain (traffic bursts at lunchtime, deadline-driven batch jobs, everyone registering in the last ten minutes). Availability, reliability and security are implicit almost everywhere, but only become *architecture* characteristics if they pass Step 3.

Record where each candidate came from (explicit / business / implicit) and the line that triggered it.

### Step 3 — Apply the three-part test
A candidate is an architecture characteristic only if **all three** hold:
1. **Not domain functionality.** Litmus test: can you discuss it without knowing the business domain (elasticity, deployability), or does implementing it need a domain expert ("reputation score", "pricing rules")? The latter is a requirement, not a characteristic.
2. **Needs structural support.** Does it require special structure (a separate component or service, isolation, a queue, replication, a plug-in mechanism)? If ordinary good coding hygiene covers it (e.g. security when payments go through a third party), it is a *design concern*, not an architecture characteristic.
3. **Critical or important to success.** Would the system fail its purpose without it?

Keep candidates that fail the test in a "design concerns" list so they are not lost; they still guide coding.

### Step 4 — Disambiguate and define objectively
- Use the shared vocabulary in [references/characteristics-catalog.md](references/characteristics-catalog.md). If the team uses a term differently, write down *their* definition; consistency within the team beats industry purity.
- Split commonly confused pairs: scalability vs elasticity, availability vs reliability, interoperability vs compatibility, recoverability vs fault tolerance.
- **Decompose composites** into measurable parts: agility → modularity + testability + deployability; "user satisfaction" → performance + availability + ...
- For each characteristic write: **definition**, **measure**, **target**, **where measured**. Prefer percentiles and maxima over averages (an average hides the 1% of requests that are 10× slower). Define related characteristics together (performance *at* a given scale).

### Step 5 — Cut and prioritize
1. Try to remove one: "If we had to drop one, which would hurt least?" Explicit ones are usually easier to drop than implicit foundations.
2. Ask stakeholders (or propose, if working alone) the **top 3**, **unordered**. Do not try to rank the whole list; it wastes time and rarely reaches agreement. The top 3 is what trade-off decisions get checked against.
3. Watch for the **generic architecture** smell: more than ~7 characteristics, or a list that reads like a catalog. Push back.

### Step 6 — Scope by architecture quantum
An **architecture quantum** is an independently deployable unit (including its database and other runtime dependencies) with high functional cohesion, whose parts call each other synchronously.
- Ask: do different parts of the system need *different* characteristics? (e.g. a public read-heavy catalog needing elasticity vs. a back-office admin needing only reliability.)
- If yes, list the candidate quanta and assign characteristics per quantum. This is an early signal for a distributed or hybrid style; record it for style selection.
- **Synchronous calls tie operational characteristics together.** If a highly elastic part calls a less scalable part synchronously, the caller inherits the callee's limits (timeouts, cascading failures). Note where asynchronous communication (queue, events) would decouple them.
- One deployment unit with one shared database = one quantum; system-level characteristics are then correct.

### Step 7 — Record trade-offs
For each top characteristic, name what it costs (security vs performance, elasticity vs simplicity and cost, consistency vs availability). State any characteristic that was deliberately **not** chosen and why. Big decisions here deserve an ADR.

### Step 8 — Define governance (fitness functions)
For every top-3 characteristic (and any structural rule the team cares about), propose at least one **fitness function**: an automated, objective check that it still holds. Types: architecture/dependency tests, metrics thresholds in CI, load tests, production monitors and alerts, chaos experiments. See [references/fitness-functions.md](references/fitness-functions.md) for patterns and tools per ecosystem.
Explain to developers *why* each check exists before turning it into a failing build.

### Step 9 — Write the output
Write `docs/architecture/characteristics.md` using [templates/characteristics.md](templates/characteristics.md) (or the path the team prefers). This file is the input for style selection, component design, risk analysis and code review.

---

## B. Review an existing codebase

1. **Find the intended characteristics**: `docs/architecture/characteristics.md`, ADRs, READMEs, SLOs, issue tracker, and **specs linked from the README** (product specs, technical specs, design docs; follow the links if your tools can open them). Non-functional requirements tables and stated design principles ("nothing is lost", "works offline") are the richest source. If nothing exists, say so and run Mode A in a lightweight form with the user.
2. **Identify the system type** (see the table in Mode A, Step 1) so you look for the right evidence.
3. **Infer what the code actually supports.** Look for evidence, not intentions:
   - Deployment units and databases (Dockerfiles, compose/Kubernetes/serverless manifests, IaC, app store configs) → actual quanta.
   - Communication: synchronous HTTP/gRPC chains vs queues/events; timeouts, retries, circuit breakers, idempotency.
   - Scaling: autoscaling config, statelessness, caching, connection pools.
   - Availability/recoverability: replicas, health checks, backups, migration strategy.
   - Client apps: which thread draws and handles gestures; rendering libraries; what is cached in memory and how much; how data is persisted (atomic writes, autosave); lifecycle and interruption handling (backgrounding, calls, low memory); permissions; network use.
   - Structural: module boundaries, dependency direction, cycles, size and complexity of hot spots, test coverage and quality.
   - Governance: existing architecture tests, perf tests and benchmarks, CI gates, dashboards, alerts.
4. **Compare spec with code.** Where the technical spec chose a library, pattern or structure and the code uses something else, report it as **drift**, and ask whether a decision record explains it. Drift is often the most valuable finding: the spec's reasoning for a characteristic may no longer hold.
5. **Classify each characteristic** with one status:
   - **Supported**: structure exists and a fitness function or measurement shows it holds.
   - **Unverified**: structure looks right but nothing has measured it yet (common for timing, latency and performance on real devices). Not the same as a gap: the fix is a measurement, not a redesign.
   - **Gap**: no structural support, or the code works against it.
   - **Drift**: the code departs from what the spec planned for it.
   - **Over-built**: structure for a characteristic nobody needs (e.g. microservices for a 3-person internal tool).
6. **Report** in a table: characteristic → target → evidence found → status → risk (high/medium/low) → smallest fix. Then list the **existing guards**: fitness functions already in place (architecture tests, i18n key tests, CI gates, benchmarks). They show what is protected and where protection is missing. Other typical findings:
   - Synchronous call chain between parts with very different scale or availability needs.
   - Missing implicit characteristic for the domain (no burst handling for a ticketing system; no memory budget for a media app on older phones).
   - A requirement with no code at all (check the non-functional list, not only features).
   - Important characteristic with no fitness function.
7. Recommend the **smallest** changes that close the high-risk items: measurements for *Unverified*, fitness functions for unguarded characteristics, a decision record for *Drift*, restructuring last.

Review mode is read-only: do not write files into the reviewed repository unless the user asks. Offer the characteristics document as an output instead.

---

## C. Respect characteristics while writing code

When generating or changing code in a repo with a characteristics file:
1. Read it first. Identify which quantum the change belongs to and its characteristics.
2. Let the **top 3** decide ties between implementation options, and say which one decided it.
3. **Do not add structure for characteristics that are not on the list** (no queues, caches, plug-in systems or service splits "just in case"). If you think one is missing, raise it instead of silently building for it.
4. Do not create synchronous dependencies from a quantum with demanding operational characteristics onto a weaker one without flagging it.
5. If the change could break an existing fitness function, run or update it; if a top characteristic has none, suggest one.

---

## Output style
- Lead with the top 3 and the quanta; details after.
- Every characteristic has a measure and target, or is explicitly marked `TBD: <question to ask>`.
- Name trade-offs plainly. No characteristic without a reason linked to a requirement or context line.
- Keep the whole document readable in five minutes.
