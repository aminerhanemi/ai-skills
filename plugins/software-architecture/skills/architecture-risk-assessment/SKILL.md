---
name: architecture-risk-assessment
description: Identify, rate, track and mitigate architecture risk with a two-dimension risk matrix (impact × likelihood), risk assessments by area and criterion with trend direction, and collaborative risk storming (individual identification, consensus, mitigation). Use when asked "what are the risks in this architecture?", before a release or a big design commitment, after adding a major feature, when preparing a risk review or a risk storming session, when explaining a mitigation's cost to stakeholders, or when rating delivery risk of user stories. Includes a script for assessments and for consolidating participants' ratings.
---

# Architecture risk assessment

Every architecture carries risk: availability, scalability, elasticity, data integrity, security, performance. The aim is to **find** it before production does, **rate** it consistently, **track** whether it's improving, and **mitigate** what's worth the cost. No single person sees all the risk; the method is built for groups.

## The risk matrix
Rate each risk on two dimensions, 1 (low), 2 (medium), 3 (high), and multiply:

| Impact ↓ / Likelihood → | Low (1) | Medium (2) | High (3) |
|---|---|---|---|
| **Low (1)** | 1 | 2 | 3 |
| **Medium (2)** | 2 | 4 | 6 |
| **High (3)** | 3 | 6 | 9 |

- **1–2 = low**, **3–4 = medium**, **6–9 = high**.
- **Rate impact first**, then likelihood. Impact: what happens to users and the business if it occurs. Likelihood: given the current design and environment, how probable it is.
- **Unknown or unproven technology gets 9.** If nobody can judge the likelihood, the matrix can't help; treat it as the highest risk until someone can.
- Write one sentence of rationale for every rating; the reason is more useful than the number.

## Risk assessment (report)
A grid of **areas** (services, components or domains) × **criteria** (characteristics such as availability, elasticity, security, data integrity), each cell holding a matrix score.
- **Totals** per criterion and per area show where risk concentrates.
- **Filter** for the audience: show only high risks in a status meeting; the full grid in a design review.
- **Show direction** over time without ambiguous arrows: write the score with the value it's trending toward (`4 → 6` getting worse, `6 → 3` improving), or `+`/`−` with a legend. Base direction on measurements (fitness functions, incidents, load tests) wherever possible, not impressions.
- Don't rely on color alone: label cells `LOW`, `MED`, `HIGH` so the report works in print and for color-blind readers.

Use the script to compute it (see below) and [templates/risk-assessment.md](templates/risk-assessment.md) to present it.

## Risk storming (collaborative)
Use it for any important system, periodically and after major changes. Detailed facilitation guide: [references/risk-storming.md](references/risk-storming.md).

1. **Prepare.** One up-to-date architecture diagram (whole system for a broad review, a focused diagram for one area) and **one risk dimension** per session (e.g. availability). Several dimensions in one session blur the discussion; if unavoidable, label every rating with its dimension.
2. **Identify individually.** Each participant rates risks on the diagram alone, before any discussion, so nobody anchors the others. Invite architects **and** senior developers and tech leads: they know the implementation, and what they don't know (a technology nobody on the team understands) is itself a risk.
3. **Reach consensus together.** Put all ratings on the diagram. Skip discussion where everyone agrees. Discuss every **disagreement** and every risk **only one person** saw: often that person knows something the others don't (a past outage, a load pattern), or the risk is a knowledge gap.
4. **Mitigate together.** For each agreed medium or high risk, propose changes (redundancy, splitting a database, a queue for back pressure, caching, separate gateways per user type, an SLA check for an external dependency…). Estimate cost and residual risk.
5. **Decide with stakeholders.** Mitigation costs money; the business decides whether the risk is worth it. Offer **cheaper partial options** when the full fix is rejected. Record significant mitigations as ADRs and update the diagram.

## Modes

**Analyze a design or codebase alone (no group available).** Play the role of several reviewers: go through each component and link on the diagram for the chosen dimensions, rate with the matrix, and write the rationale. Look especially at: single points of failure, external dependencies (check their published SLA or SLO), synchronous chains, shared databases, components that must absorb bursts, shared entry points mixing user types with different permissions, technologies the team hasn't used before, and data loss paths. Mark your ratings as a *first pass* and recommend a risk storming session to confirm them.

**Prepare a risk storming session.** Produce the invitation (diagram link, dimension, date, instructions, matrix), a rating sheet, and the agenda. Then consolidate the returned ratings with the script's `storm` command, which lists agreements, disagreements and single-person risks to discuss.

**Track risk over time.** Keep the assessment CSV in the repo (e.g. `docs/architecture/risks.csv`); each review produces a new one; compare with `--previous` to show direction.

**Story risk (delivery).** The same matrix rates user stories for an iteration: impact if the story isn't finished × likelihood it won't be. Flag the highs early.

## The script
`scripts/risk.py` (standard library only). Input CSV columns: `area,criterion,impact,likelihood,note` (impact and likelihood as 1–3 or low/medium/high, or `unknown`, which scores 9).

```bash
python3 scripts/risk.py assess risks.csv [--previous last-quarter.csv] [--min medium] [--format markdown|text]
python3 scripts/risk.py storm ratings.csv     # extra first column: participant
```

`assess` prints the area × criterion grid with labels and trend, totals, and the list of risks ordered by score. `storm` groups individual ratings by area and dimension and marks each as **agreed**, **disagreement** (spread of scores) or **single rater**, which is the discussion agenda.
