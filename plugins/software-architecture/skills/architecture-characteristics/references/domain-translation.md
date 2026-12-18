# Translating business language into characteristics

Stakeholders talk about outcomes; architects talk about "-ilities". Use these tables as a starting point, then confirm with the stakeholder. **One business concern almost always maps to several characteristics.**

## Business concerns

| Business concern | Usually implies |
|---|---|
| Mergers and acquisitions, partner ecosystem | Interoperability, extensibility, adaptability, scalability |
| Time to market, "ship faster" | Modularity, testability, deployability (= agility) |
| User satisfaction, retention | Performance, availability, fault tolerance, plus the agility trio (fast fixes) and security |
| Competitive advantage | Agility trio, scalability, availability, fault tolerance |
| Tight time and budget | Simplicity, feasibility (and fewer characteristics overall) |
| Regulatory deadline ("must finish X by close of day") | Performance **and** availability, scalability (volume grows), reliability, recoverability (restart where it stopped), auditability |
| Fraud history, legal exposure | Security, auditability; ask what exactly happened before designing |
| International expansion | Localization/i18n, legal (data residency), possibly continuity across regions |
| Franchise / multi-tenant / per-location rules | Customizability, extensibility; cost constraints (feasibility) |
| Low-skilled or high-turnover users | Usability, learnability (mostly design) |
| Cost reduction | Simplicity, feasibility, elasticity (pay for what you use) |

**Trap:** "time to market" is not agility alone, and a deadline is not performance alone. If you map a concern to a single characteristic, look again.

## Phrases in requirements and what to suspect

| Phrase or signal | Suspect |
|---|---|
| A number of users, requests, records | Scalability; ask about peaks → elasticity |
| Events with a start time: sales launches, registration windows, auctions, mealtimes, end of month | Elasticity |
| "Real-time", "live", "instantly" | Performance (latency), possibly ordering → reliability |
| "Must not lose", "exactly once", "in the order received" | Reliability, data integrity |
| "24/7", "global", "always on" | Availability, continuity |
| Calls to third-party services | Reliability and fault tolerance of the integration; decide whether the feature degrades or fails |
| Batch jobs with deadlines | Performance, recoverability (restartable), scalability |
| Payments, health, personal data | Security, legal, privacy, auditability; check whether a third party removes the structural need |
| "Track", "trace", "history of" | Auditability, supportability |
| "Configurable per customer/region/store" | Customizability, extensibility |
| "Integrate with partners", APIs for others | Interoperability, contract versioning |
| Mobile, poor networks | Performance budgets (payload size, first render) |
| Small team, first version, uncertain product | Simplicity, feasibility, deployability; consider a sacrificial architecture |
| "Smooth", "60 fps", "no lag", "feels instant" | Responsiveness; check which thread does the drawing |
| "Works offline", "no account needed" | Offline capability; privacy is then often a design concern, not structure |
| "Nothing is lost", "autosave", "survives a crash" | On-device data durability, recoverability |
| "In sync", "lines up", "on the beat", "real-time" (media, games, control) | Timing accuracy; ask for the tolerance in ms |
| "Older phones", "low-end devices", "long recordings", "large files" | Resource efficiency (memory budget), responsiveness |
| "iOS and Android", "one codebase", "Windows and Mac" | Platform portability |
