# Architecture characteristics: <system name>

Status: draft | agreed  ·  Last reviewed: <date>  ·  Owners: <names>
System type: <server / client app / real-time / pipeline / embedded>  ·  Sources: <specs, docs, commit reviewed>

## Top 3 (unordered)
1. <characteristic>: <one-line reason linked to a requirement or context>
2. ...
3. ...

## Quanta
| Quantum (independently deployable part) | Characteristics | Notes (sync/async links to other quanta) |
|---|---|---|
| <e.g. Public catalog> | Elasticity, performance, availability | Reads from Orders asynchronously |
| <e.g. Back office> | Reliability, security | |

If the system is a single deployable unit with one database, write "Single quantum" and skip the table.

## Characteristics
| Characteristic | Source (explicit / business / implicit) | Triggered by | Definition for this system | Measure | Target | Fitness function | Status |
|---|---|---|---|---|---|---|---|
| Elasticity | implicit | "Orders peak at lunchtime" | Handles sudden load spikes without errors | Error rate & p95 latency during 10× burst | < 1% errors, p95 < 800 ms | Weekly burst test in k6 | Unverified |
| ... | | | | | | `TBD` | Supported / Unverified / Gap / Drift |

## Existing guards
- <fitness functions already in place: CI gates, architecture tests, i18n key tests, benchmarks>

## Considered and not chosen
| Candidate | Why not an architecture characteristic |
|---|---|
| Security (payments) | Payments handled by a third-party provider; standard hygiene suffices → design concern |
| Customizability | Handled in code with a strategy pattern; no special structure needed |

## Design concerns (guide coding, no special structure)
- <e.g. i18n of UI strings, accessibility, input validation>

## Trade-offs
- <e.g. Elasticity favors stateless services and a queue in front of order processing, at the cost of more operational complexity and eventual consistency for order status.>

## Open questions
- [ ] <question> (ask: <who>)

## Related decisions
- ADR-<n>: <title>
