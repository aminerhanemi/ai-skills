# Architecture style: <system name>

Status: proposed | accepted · Date: <date> · Deciders: <names>
Inputs: <characteristics file, component map, constraints>

## Decision
<Style or hybrid, in one sentence. E.g. "A modular monolith, with reporting extracted as a separate service fed by events.">

## Drivers
- Top characteristics: <1, 2, 3>
- Quanta: <one / several, which parts differ and how>
- Domain shape: <independent workflows / tightly interconnected / lots of variation / transformation flow>
- Constraints: <budget, deadline, team skills, existing systems, DevOps maturity>

## Options compared
| Style | Fit on top characteristics | Domain fit | Main risk | Verdict |
|---|---|---|---|---|
| <style> | <ratings or notes> | <good/poor and why> | <risk> | chosen / rejected |

## Data
| Data | Owner (component or service) | Store | Who else reads it, and how |
|---|---|---|---|

## Communication
| From | To | Sync / async | Why |
|---|---|---|---|

## Distributed concerns (if distributed)
<How the design handles failures, latency, security between services, logging and tracing, transactions, contract versioning. Or: "Not applicable: single deployable.">

## Style rules the code must follow
| Rule | Fitness function |
|---|---|
| <e.g. no service reads another service's tables> | <CI check / test / monitor> |

## Trade-offs accepted
- <what we give up, and why it's acceptable now>

## Revisit when
- <signals that would reopen the decision: load, team growth, new characteristics>
