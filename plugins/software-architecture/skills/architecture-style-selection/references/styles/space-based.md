# Space-based

**Shape:** the database is removed from the request path. Many identical **processing units** each hold the application logic and an **in-memory data grid** (replicated cache). Infrastructure ("virtualized middleware") routes requests, keeps caches in sync and starts or stops units with load. Data reaches the database asynchronously.

**Parts**
- **Processing unit:** application code plus in-memory data; can be the whole app or a domain slice.
- **Messaging grid:** receives requests and routes them to an available unit.
- **Data grid:** replicates in-memory data between units (the most important part).
- **Processing grid (optional):** orchestrates requests that need several kinds of units.
- **Deployment manager:** starts and stops units as load changes.
- **Data pumps:** send updates asynchronously (usually via queues) to **data writers**, which update the database.
- **Data readers:** load data from the database into the caches at startup or after a crash.

**Trade-offs to plan for**
- **Data collisions:** two units update the same cached data before replication catches up (e.g. both sell the last item). Their rate grows with number of units, update rate and replication latency, and shrinks with cache size. Estimate it; pick the design accordingly.
- **Replicated vs distributed caching:** replicated (every unit has a copy) is fast and fault tolerant but suits small data and low update rates; distributed (a central cache service) handles large data and strong consistency but adds latency. Near-cache hybrids are usually not worth their inconsistency.
- Database writes are eventual; reporting runs off the database.
- Very hard to test at realistic load; complex and expensive.

**Fits when:** sudden, extreme spikes of concurrent users or very high throughput on shared data: ticket sales, online auctions, flash sales, some trading and gaming back ends.

**Avoid when:** large datasets that don't fit in memory, strict consistency on every write, tight budgets, or teams without experience operating this kind of infrastructure.

**Typical violations to look for in review**
- Processing units reading or writing the database synchronously in the request path.
- Caches holding data too large or changing too fast for replication.
- No collision analysis or conflict handling.

**Fitness functions:** load and burst tests with collision counts; replication-latency monitoring; alerts on data-pump queue depth.

**Ratings (1–5):** deployability 3, elasticity 5, evolutionary 3, fault tolerance 3, modularity 3, cost 2, performance 5, reliability 4, scalability 5, simplicity 1, testability 1.
