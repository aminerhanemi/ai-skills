# Facilitating a risk storming session

## Before (1–2 days ahead)
Send each participant:
- The architecture diagram (or its link), current and complete for the scope.
- The **dimension** for this session, e.g. "availability, including the availability of external dependencies".
- The risk matrix and the scoring rule (impact first, then likelihood; unknown technology = 9).
- The date and place of the group session.
- Instructions: rate on your own, don't discuss with others before the session, write one line of rationale per rating.

Common dimensions: unproven technology, performance, scalability, elasticity, availability (including transitive dependencies), data loss, single points of failure, security.

**Participants:** architects, senior developers, tech leads; for some dimensions also operations or security. Three to eight people works well.

## Rating sheet (per participant)
| Area on the diagram | Impact (1–3) | Likelihood (1–3 or unknown) | Score | Why |
|---|---|---|---|---|

Or as CSV for the script: `participant,area,criterion,impact,likelihood,note`.

## During: consensus
1. Place everyone's ratings on the diagram (sticky notes colored by level, or collected electronically by the facilitator).
2. Run `scripts/risk.py storm ratings.csv` to get the agenda: agreed items, disagreements, single-rater items.
3. Agreed items: confirm quickly, no debate.
4. Disagreements: the outliers explain their reasoning first. Either the group learns something (raise the rating) or the outlier is convinced (lower it). Record the final score and the reason.
5. Single-rater items: ask why. Typical answers: a past incident the others don't know about (keep the risk), or not knowing the technology (a knowledge risk: keep it, and plan training or a spike).
6. End with one agreed list.

## During: mitigation
For each medium and high risk:
- Brainstorm changes, from small refactorings to structural changes.
- Estimate cost (effort, licenses, infrastructure) and the risk after the change.
- Note options at several price points.
Typical mitigations:
| Risk pattern | Mitigation ideas |
|---|---|
| Single database or instance on the critical path | Clustering or replicas; split data by criticality so the critical part can be made highly available alone |
| External dependency availability | Check its SLA or SLO; timeouts and fallbacks; cache what can be cached; degrade gracefully |
| A component can't absorb bursts | Queue for back pressure; priority channels for critical users; caching frequent requests; autoscaling |
| One entry point for users with very different permissions | Separate gateways or endpoints per user type so some calls can never reach sensitive services |
| Unknown technology | Spike or prototype, training, a fallback option, an expert review |
| Data loss on failure | Durable queues, acknowledgment after processing, backups and restore drills |

## After
- Present the options and costs to the business owner; let them choose the trade-off. Offer the cheaper partial mitigation if the full one is refused.
- Record significant mitigations as ADRs and update the diagram (including SLAs of external dependencies).
- Save the consolidated ratings as the new assessment (CSV) so the next session can show direction.
- Schedule the next session: after the next major feature, a significant refactoring, or at a fixed cadence (e.g. each iteration or quarter) for critical systems.
