# Components: <system name>

Status: draft | agreed · Last reviewed: <date> · Owners: <names>
Top-level partitioning: domain | technical | mixed, because <reason or ADR link>
Discovery technique: actor/actions | workflow | event storming

## Actors and actions
| Actor | Actions |
|---|---|
| <role> | <verbs> |
| System | <scheduled or automatic actions> |

## Components
| Component | Responsibility (one sentence) | Used by | Owns requirements | Characteristics that differ | Candidate quantum |
|---|---|---|---|---|---|
| <Reservations> | <Holds books for members until pickup or expiry> | <Member, System> | <R3, R4> | <Elasticity at opening time> | <A> |

## Interactions
| From | To | What | Sync or async |
|---|---|---|---|
| <Loans> | <Fees> | <book returned late> | <async> |

## Deployment grouping
- Quantum A: <components> — characteristics: <...>
- Quantum B: <components> — characteristics: <...>
Single quantum? <yes/no>. If no, see style selection.

## Rejected alternatives
- <e.g. one Circulation component for loans and reservations: rejected because reservations peak at opening time and loans don't>

## Open questions
- [ ] <question> (ask: <who>)
