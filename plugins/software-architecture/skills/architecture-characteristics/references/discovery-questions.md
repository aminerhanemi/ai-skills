# Discovery questions

Ask the questions whose answers would change the structure most. Never invent the answers; mark unknowns as `TBD`.

## Load and traffic shape
- How many users or requests now, in a year, at the most optimistic forecast?
- Is traffic steady, or are there peaks (times of day, launches, deadlines, campaigns)? How big compared with normal?
- Where are users located? Mobile, desktop, machines (APIs)?

## Failure and time
- What happens to the business if the system is down for 5 minutes? An hour? A day?
- Which part *must* stay up when others fail? Which could degrade gracefully?
- Can any data be lost? How much (minutes, nothing)? How fast must we be back after a disaster?
- Are there hard deadlines (end-of-day processing, regulatory cut-offs)?

## Change
- How often do you expect to release? Who releases?
- What is most likely to change in the next year (rules, integrations, UI, volume)?
- Will the system need variants per customer, region or partner?
- Will other systems or companies integrate with it (now or after acquisitions)?

## Data and compliance
- What sensitive data is handled (payments, health, personal data)? Is any processing done by a third party?
- Which regulations apply? Are there data residency rules?
- Must actions be auditable? For how long must data be kept, and when must it be deleted?

## Constraints
- Budget and deadline? Is this a strategic, long-lived system or an experiment?
- Team size and experience (distributed systems, cloud, the chosen language)?
- Existing platforms or standards the company mandates?

## History
- Have there been past incidents, outages, breaches, lawsuits or failed projects related to this system? (These often hide the most important implicit characteristic.)
