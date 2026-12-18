# Event-driven

**Shape:** decoupled **event processors** that react to events asynchronously, connected by message channels (queues or topics). Can be one or many deployables; technically partitioned around events.

**Two topologies**
- **Broker:** no central controller. A processor handles an event and publishes a new event saying what it did; whoever cares reacts. Like a relay race. Very responsive, scalable, fault tolerant and easy to extend (new processors subscribe without changing others). But nobody owns the whole workflow: error handling, restarting a failed business transaction and knowing when it finished are hard.
- **Mediator:** an event mediator (orchestrator) receives the initiating event and sends commands to processors step by step, knowing the workflow's state. Better control, error handling and recoverability; less decoupled, the mediator can become a bottleneck. Use several mediators by domain or by complexity (simple rules vs long-running workflows).

**Important techniques**
- **Asynchronous processing** improves responsiveness (the user gets an answer before all work is done), not necessarily total time; plan for errors that occur after the user was told "done".
- **Error handling:** a failed event goes to a repair workflow that fixes it (automatically or by a person) and resubmits it, so the main flow keeps moving. Beware of ordering problems when repaired events re-enter.
- **Preventing data loss:** persistent queues, acknowledge only after processing (client acknowledge), and make the final write and the acknowledgment safe (last-participant support or idempotent consumers).
- **Broadcast:** a processor publishes without knowing who listens; good for extensibility, harder to trace.
- **Request-reply:** when a response is needed over messaging, use a reply queue with correlation IDs (or temporary queues).

**Choosing events vs requests:** requests (sync) for well-structured, data-driven operations where you need certainty and control over the flow; events for flexible, action-based processing that needs responsiveness and scale. Events bring eventual consistency, less control over the flow, less certainty about the outcome, and harder testing and debugging.

**Fits when:** high responsiveness, scalability and fault tolerance, many reactions to the same event, workflows that change often, real-time decisions. Often used inside other styles (microservices, space-based) as a hybrid.

**Avoid when:** the workflow needs strict control and all-or-nothing consistency, the team lacks messaging and observability skills, or simplicity and testability are top priorities.

**Typical violations to look for in review**
- Events used as remote procedure calls (a processor publishes, then blocks waiting for a specific answer).
- Processors sharing a database and coupling through it.
- No dead-letter or repair path; lost messages possible (auto-acknowledge before processing).
- Huge event payloads that couple consumers to the producer's whole model.

**Fitness functions:** tracing that every event reaches a terminal state; alerts on queue depth and dead-letter queues; contract tests for event schemas; tests that consumers are idempotent.

**Ratings (1–5):** deployability 3, elasticity 3, evolutionary 5, fault tolerance 5, modularity 4, cost 3, performance 5, reliability 3, scalability 5, simplicity 1, testability 2.
