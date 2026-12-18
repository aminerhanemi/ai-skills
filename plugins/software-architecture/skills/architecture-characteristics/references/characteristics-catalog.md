# Characteristics catalog

A shared vocabulary. No industry-wide standard exists, so treat these as defaults the team can override. For each: what it means, typical measures, and the structural decisions it usually drives.

## Operational

| Characteristic | Meaning | Typical measures | Structure it tends to drive |
|---|---|---|---|
| Availability | The system is up and reachable when users need it | Uptime % per period, error rate, time to restore | Redundancy, health checks, no single points of failure, graceful degradation |
| Reliability | It keeps working correctly *during* use (no dropped sessions, lost or corrupted data) | Failed transactions %, data integrity incidents, MTBF | Transactions, idempotency, ordering guarantees, retries with backoff |
| Performance | Response time and throughput for given work | p50/p95/p99 latency, max latency, throughput, page-render budgets, payload size budgets | Caching, data locality, fewer network hops, async processing |
| Scalability | Performance holds as users or load grow steadily | Latency/throughput at N concurrent users, cost per request at scale | Statelessness, horizontal scaling, partitioning data |
| Elasticity | Handles sudden *bursts* of load | Time to scale out, error rate during spikes, max burst handled | Autoscaling, queues as buffers, fast startup, in-memory data |
| Fault tolerance | Keeps (partly) working when some parts fail | Behavior under injected failures, blast radius | Isolation (bulkheads), circuit breakers, fallbacks, async links |
| Recoverability | How fast and how completely it comes back after failure or disaster | RTO (time), RPO (data loss), time to resume interrupted jobs | Backups, checkpoints/restartable jobs, replication, runbooks |
| Continuity | Disaster recovery across sites/regions | Failover time, regional outage drills | Multi-region deployment, data replication |
| Robustness | Handles bad input, boundary conditions and environment problems | Behavior in edge-case and outage tests | Validation at boundaries, timeouts, defensive integration code |

**Confusable pairs**
- *Scalability vs elasticity*: steady growth vs sudden spikes. A hotel booking site needs the first; a ticket-sale launch needs both.
- *Availability vs reliability*: "can I reach it?" vs "does it keep working correctly while I use it?". A system can be reachable but drop half of its transactions.
- *Fault tolerance vs recoverability*: keep running through failure vs come back after it.

## Client apps and real-time (mobile, desktop, browser, offline-first, media)

Server-side terms (scalability, availability) often don't apply to an app running on one device. These usually matter instead.

| Characteristic | Meaning | Typical measures | Structure it tends to drive |
|---|---|---|---|
| Responsiveness | The UI reacts at once and never stutters | Frame rate while scrolling/animating (e.g. 60 fps, dropped-frame bursts), input-to-response latency, startup time | Drawing and gestures off the main JS/UI-logic thread (native or GPU rendering), virtualized lists, precomputed summaries instead of raw data |
| Resource efficiency | Fits the device's memory, battery, CPU, storage and download size | Peak memory on a low-end target device, battery drain per hour, app size, storage per unit of content | Streaming instead of loading whole files, caches with limits, compressed formats, work moved to native code |
| On-device data durability | User data survives crashes, kills, full disks and interruptions | Data lost in kill/interrupt tests, half-written files | Atomic writes (temp file then rename), autosave, write-ahead or append-only files, recovery on launch |
| Offline capability | Works without a network | Features available offline; behavior when the network returns | Local-first storage, sync queues, conflict handling |
| Timing accuracy | Events happen, or are recorded, at the right instant | Offset or jitter in ms against a reference (e.g. audio sync within 10 ms) | One shared clock, scheduling ahead, latency compensation, measurement and calibration |
| Platform portability | One product behaves the same on several OSes or devices | Features that pass on each platform | Shared core with thin platform adapters, cross-platform frameworks, native modules behind interfaces |

**Confusable:** *responsiveness vs performance*: performance is how fast work completes; responsiveness is whether the user ever waits on or sees a stutter. Heavy work can be slow but still responsive if it runs off the UI thread with progress.

## Structural

| Characteristic | Meaning | Typical measures | Structure it tends to drive |
|---|---|---|---|
| Maintainability | Ease of changing and fixing the system | Change lead time, defect rate after change, complexity metrics | Clear module boundaries, low coupling |
| Modularity | Built from cohesive parts with controlled dependencies | Dependency cycles, coupling metrics, module size | Enforced boundaries, dependency rules |
| Testability | Ease and completeness of automated testing | Coverage *with meaningful assertions*, test run time, flaky test rate | Dependency inversion at boundaries, isolated modules |
| Deployability | Ease, frequency and safety of releasing | Deploy frequency, deploy duration, failed-deploy %, rollback time | Smaller deployable units, automation, backward-compatible contracts |
| Extensibility | Adding new behavior without changing the core | Time/size of change to add a variant | Plug-in points, microkernel, strategy/template patterns |
| Configurability / customizability | Behavior changed by configuration or per tenant/location | Number of variants supported without code changes | Rules/config engines, plug-ins |
| Interoperability | Easy integration with *other systems* | Time to integrate a new partner | Published, versioned APIs, standard protocols, anti-corruption layers |
| Compatibility | Conformance to industry/domain standards; coexisting with other software | Standards compliance tests | Standard formats and protocols |
| Portability | Runs on more than one platform, cloud or database | Effort to move | Abstraction layers over platform-specific services |
| Upgradeability | Ease of moving users/servers to a new version | Upgrade time, downtime during upgrade | Versioned schemas, migrations, backward compatibility |
| Installability | Ease of installing on all required platforms | Install time, steps, failure rate | Packaging, self-contained artifacts |
| Reusability (leverageability) | Reusing parts across products | Number of consumers | Shared libraries or services (beware coupling cost) |
| Localization / i18n | Multiple languages, currencies, units, formats | Locales supported | Externalized strings and formats; usually design, rarely structure |
| Supportability | Ease of diagnosing problems in production | Mean time to diagnose | Structured logging, tracing, correlation IDs |

**Composite**: *Agility* = modularity + testability + deployability. Never design for "agility" directly; design for its parts.

## Cross-cutting

| Characteristic | Meaning | Structure it tends to drive |
|---|---|---|
| Security | Confidentiality, integrity, non-repudiation, accountability, authenticity | Isolating sensitive processing in its own component/service, encryption at rest and in transit, secrets management |
| Authentication / authorization | Who you are / what you may do, down to field level if needed | Central identity provider, policy enforcement points |
| Privacy | Hiding data even from internal staff | Encryption with restricted keys, data segregation |
| Legal / compliance | Regulations on data and operation (GDPR, SOX, HIPAA, PCI, data residency) | Data location constraints, audit trails, retention rules |
| Auditability | Proving who did what and when | Append-only audit logs, event sourcing |
| Archivability | Data must be archived or deleted after a period | Retention jobs, archive stores |
| Accessibility | Usable by people with disabilities | Mostly design; structure only if multiple front-ends |
| Usability / learnability | Little training needed to reach goals | Mostly design |
| Feasibility / simplicity | Can be built with the budget, time and skills available | Simpler styles, monoliths, buy over build |

## Team-specific characteristics
Teams may need a characteristic no catalog has, often born from a past incident (e.g. "the system must keep working if we lose the connection to a regional office" = a mix of availability, fault tolerance and recoverability). Give it a name the team understands, then define it in terms of the measurable characteristics above.
