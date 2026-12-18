# Pipeline (pipes and filters)

**Shape:** data flows through a chain of independent processing steps (**filters**) connected by one-way **pipes**. Usually one deployable. Technically partitioned.

**Filter kinds**
- **Producer:** starts the flow (reads input, receives a request).
- **Transformer:** changes the data (map, enrich, convert).
- **Tester:** checks a condition and decides whether or where data continues (filter, route).
- **Consumer:** ends the flow (writes to a database, sends output, displays).
Filters are stateless and don't know about each other; they agree only on the data format passed through the pipes. Each filter does one thing; compose them for complex work.

**Fits when:** the work is naturally a sequence of one-direction transformations: ETL and data ingestion, media or document processing, compilers, log and telemetry processing, simple integration flows. Unix pipes and many streaming tools are this style.

**Avoid when:** the flow needs back-and-forth interaction between steps, steps need shared state, or parts need independent scaling and high availability (it's still a monolith; for scale, distribute the filters over a broker, which turns it into event-driven).

**Typical violations to look for in review**
- Filters calling each other directly or sharing mutable state.
- A filter doing several jobs (transform and route and write).
- Pipes passing ever-larger objects because no filter owns the format.

**Fitness functions:** tests per filter with fixed input/output samples; format (schema) validation at pipe boundaries; a rule that filters don't import each other.

**Ratings (1–5):** deployability 2, elasticity 1, evolutionary 3, fault tolerance 1, modularity 3, cost 5, performance 2, reliability 3, scalability 1, simplicity 5, testability 3.
