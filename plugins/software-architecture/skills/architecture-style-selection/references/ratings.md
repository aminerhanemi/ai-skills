# Style ratings

Relative ratings, 1 (weak) to 5 (strong), of each style's natural tendency for common characteristics. **Overall cost: more stars = cheaper.** Ratings come from *Fundamentals of Software Architecture* (Richards and Ford, 2020); use them as a conversation starter, not a verdict. A good design can lift a weak rating at some cost, and a poor one can sink a strong one.

| Style | Partitioning | Quanta | Deployability | Elasticity | Evolutionary | Fault tolerance | Modularity | Overall cost | Performance | Reliability | Scalability | Simplicity | Testability |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Layered | Technical | 1 | 1 | 1 | 1 | 1 | 1 | 5 | 2 | 3 | 1 | 5 | 2 |
| Pipeline | Technical | 1 | 2 | 1 | 3 | 1 | 3 | 5 | 2 | 3 | 1 | 5 | 3 |
| Microkernel | Domain and technical | 1 | 3 | 1 | 3 | 1 | 3 | 5 | 3 | 3 | 1 | 4 | 3 |
| Service-based | Domain | 1 to many | 4 | 2 | 3 | 4 | 4 | 4 | 3 | 4 | 3 | 3 | 4 |
| Event-driven | Technical | 1 to many | 3 | 3 | 5 | 5 | 4 | 3 | 5 | 3 | 5 | 1 | 2 |
| Space-based | Domain and technical | 1 to many | 3 | 5 | 3 | 3 | 3 | 2 | 5 | 4 | 5 | 1 | 1 |
| Service-oriented (orchestration-driven) | Technical | 1 | 1 | 3 | 1 | 3 | 3 | 1 | 2 | 2 | 4 | 1 | 1 |
| Microservices | Domain | 1 to many | 4 | 5 | 5 | 4 | 5 | 1 | 2 | 4 | 5 | 1 | 4 |

**Modular monolith** is not rated in the source. It shares the layered monolith's single deployment, low cost and simplicity, with better modularity, testability and evolvability thanks to domain partitioning, and a clearer path to service-based or microservices later. Its operational ratings (elasticity, scalability, fault tolerance) stay as low as any monolith's.

## Mapping other characteristics onto the rated ones
| Your characteristic | Look at |
|---|---|
| Agility, time to market | Deployability, testability, modularity |
| Maintainability | Modularity, testability, simplicity |
| Availability | Fault tolerance, reliability |
| Feasibility, small budget | Overall cost, simplicity |
| Extensibility, customizability | Evolutionary, plus domain fit (microkernel) |
| Responsiveness | Performance, elasticity |
| Data consistency | Not rated: favors monoliths and service-based (local transactions) over microservices, event-driven and space-based (eventual consistency) |
| Security isolation | Not rated: favors styles with separate deployables for sensitive parts |

## Reading the matrix
- Monoliths (layered, pipeline, microkernel) win on cost and simplicity, lose on elasticity, scalability and fault tolerance.
- Distributed styles win operationally and lose on cost and simplicity; testability varies (good for service-based and microservices, poor for event-driven and space-based).
- **Service-based** is the pragmatic middle: no 1-star ratings, several 4s.
- A **1 on one of your top-3 characteristics** is a red flag that needs a specific design answer or a different style.
