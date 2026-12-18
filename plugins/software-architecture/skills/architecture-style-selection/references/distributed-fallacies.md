# Costs of going distributed

Every distributed style pays these costs. Before recommending one, state how the design pays each; if the answers are expensive or unknown, prefer a monolith or service-based.

## The eight fallacies of distributed computing
Assumptions people make that are false (Deutsch and colleagues at Sun, 1994).

| Fallacy | Reality | Design answers | Review question |
|---|---|---|---|
| The network is reliable | Calls fail or get no answer, even between healthy services | Timeouts, retries with backoff, idempotent operations, circuit breakers, async messaging with durable queues | What happens to the caller when this call never returns? |
| Latency is zero | A remote call costs milliseconds, a local call nanoseconds; chains multiply it | Coarser services, fewer hops, caching, async where the result isn't needed now; know your real average and p95 latency | How many remote calls does the main workflow make, in sequence? |
| Bandwidth is infinite | Chatty calls and large payloads saturate the network at scale ("stamp coupling": sending whole objects when a field is needed) | Send only needed fields, field selection in APIs, pagination, compression, events with the minimum payload | How many bytes does this call send, times calls per second? |
| The network is secure | Every remote endpoint is an attack surface | Authenticate and authorize every service-to-service call, encrypt in transit, least privilege, zero-trust networking | Can anything inside the network call this endpoint without credentials? |
| The topology never changes | Routers, firewalls, IPs, cloud networks change, often without notice | Service discovery, no hard-coded addresses, health checks, talk to operations | What breaks if this service moves or the network is reconfigured? |
| There is only one administrator | Many teams and operators own pieces of the infrastructure | Clear ownership, shared runbooks, infrastructure as code, coordination channels | Who do we call when the link between A and B fails? |
| Transport cost is zero | Distribution costs hardware, network gear, gateways, licenses, and operations effort | Budget it up front; compare with the monolith | Does the budget include gateways, brokers, observability and the people to run them? |
| The network is homogeneous | Mixed vendors, protocols and hardware behave differently | Standard protocols, contract tests, avoid vendor-specific behavior on critical paths | Are all links using protocols both sides support the same way? |

## Other distributed concerns
- **Logging and tracing:** a request crosses many processes and logs. Use correlation IDs, centralized logs and distributed tracing from day one; without them root-cause analysis is guesswork.
- **Transactions:** an all-or-nothing update across services isn't available like a local database transaction. Options: keep the transaction inside one service (redraw boundaries), sagas with compensating actions, or accept eventual consistency. Each costs complexity; prefer redrawing boundaries.
- **Contracts and versioning:** services agree on message and API formats owned by different teams. Version contracts, keep backward compatibility, publish deprecation timelines, use contract tests. Strict, typed contracts give certainty but couple more; loose ones (only needed fields) evolve more easily.
- **Testing:** end-to-end tests need many services running; invest in contract tests and good test environments.
- **Operations:** deployment automation, monitoring, alerting and on-call for every deployable. Low DevOps maturity makes fine-grained distribution painful.
