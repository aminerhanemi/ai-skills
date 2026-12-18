---
name: architecture-decision-records
description: Decide, write, review, supersede and find Architecture Decision Records (ADRs), short documents that record one architecturally significant decision with its context, justification, consequences and how compliance is checked. Use when a structural, technology, dependency, interface or process decision is made or debated, when someone asks "why did we do it this way?", when documenting an existing architecture, turning a standard into a justified rule, or before changing code that an existing decision governs. Includes a script to create, supersede, index and lint ADRs.
---

# Architecture decision records

An architecture decision is only useful if people can find it, understand **why** it was made, and see how it's enforced. ADRs do that in one or two pages per decision.

## When a decision deserves an ADR
Write one when the decision is **architecturally significant**, meaning it affects:
- **Structure**: styles, patterns, boundaries (e.g. services sharing data or not).
- **Architecture characteristics**: a choice made for performance, scalability, security… (even a technology choice qualifies when it's made for a characteristic).
- **Dependencies**: coupling between components or services.
- **Interfaces**: how components and services are reached, contracts, versioning and deprecation.
- **Construction techniques**: platforms, frameworks, tools or processes that shape the architecture.

If unsure, write a short one: an unrecorded decision gets re-argued; a recorded small one costs minutes. Standards ("all database access goes through the owning service") are decisions too; an ADR forces them to have a reason.

## Three traps, in the order teams hit them
1. **Covering your assets:** avoiding or endlessly deferring the decision for fear of being wrong. Decide at the *last responsible moment* (enough information to justify it, before it blocks the team) and stay close to the developers implementing it so you can adjust quickly.
2. **Groundhog day:** the same decision is debated again and again because nobody recorded *why*. Every ADR gives both a **technical** and a **business** justification (cost, time to market, user satisfaction, strategic position). If you can't name any business value, reconsider the decision.
3. **Email-driven architecture:** decisions live in emails and chat threads, get lost or contradict each other. Keep one place of record; messages only say a decision exists, who it affects, and link to it.

## Writing an ADR
Use [templates/adr.md](templates/adr.md) or create it with the script (below). Sections:

| Section | What goes in |
|---|---|
| **Title** | Sequential number + short, unambiguous phrase: "12. Use asynchronous messaging between Orders and Billing" |
| **Status** | `Proposed`, `Accepted`, `Superseded by N`, optionally `Request for comments (deadline YYYY-MM-DD)` |
| **Context** | The forces that require a decision, and the realistic options, concisely. This section doubles as documentation of that part of the architecture |
| **Decision** | The choice in an affirmative voice ("We will …", not "I think … could be best"), then the **justification**: why this option, technically and for the business. Emphasize *why* over *how* |
| **Consequences** | The impact, good and bad, and the **trade-offs** accepted (what characteristic was favored over which). Record objections that were weighed, so they aren't raised again as if new |
| **Compliance** | How we'll know the decision is followed: a fitness function (what it checks, where it lives, when it runs) or a manual check. Note any code changes the check needs (e.g. a marker annotation) |
| **Notes** | Author, approval date and approver, superseded date, last modified |
| **Alternatives** (optional) | Deeper analysis of each option when Context would get too long |

Writing checklist:
- [ ] One decision per ADR.
- [ ] Context names the options actually considered.
- [ ] Decision starts with "We will" and states the reason in plain words.
- [ ] Business justification present.
- [ ] At least one honest negative consequence.
- [ ] Compliance says *how* and *where* it's checked.
- [ ] Links to the ADRs it depends on or supersedes, and to the characteristics it serves.

## Status and approval
- **Proposed**: needs approval from someone else (lead architect, review board). **Accepted**: approved, ready to implement. **Superseded**: replaced; only an *accepted* ADR can be superseded (a proposed one is just edited).
- **Request for comments** with a deadline avoids endless debate: when the date comes, incorporate the comments and decide.
- Agree on **who may self-approve**. A good start: anything above an agreed cost (licenses, hardware, effort × rate), anything affecting other teams or systems, and anything with security implications needs approval beyond the author. Write these criteria down once for the whole team.

## Changing a decision
Never rewrite an accepted ADR's decision. Create a new ADR that **supersedes** it; mark the old one `Superseded by N` and the new one `Supersedes M`. The chain keeps the history of why the decision changed and answers "why didn't we keep doing X?".

## Where ADRs live
- One file (or wiki page) per decision, numbered, in one agreed place.
- **In the repository** (default for this skill: `docs/architecture/decisions/`): versioned with the code, reviewed in pull requests, visible to developers. Good for decisions about that application.
- **In a wiki or shared space** for decisions others need without repo access, or that span applications. Organize by scope: *application* (with a *common* section for decisions shared by all apps), *integration* (between systems), *enterprise* (global, e.g. "only the owning system accesses its database").
- Keep the names consistent across teams.

## The script
`scripts/adr.py` (Python standard library only) manages a folder of Markdown ADRs:

```bash
python3 scripts/adr.py new "Use asynchronous messaging between Orders and Billing" [--status Proposed] [--dir docs/architecture/decisions]
python3 scripts/adr.py supersede 12 "Use REST between Orders and Billing"   # new ADR, links both ways
python3 scripts/adr.py status 13 Accepted
python3 scripts/adr.py list
python3 scripts/adr.py index      # writes README.md with a table of all ADRs
python3 scripts/adr.py lint       # missing sections, invalid status, broken supersede links, passive decisions; exit 1 on errors (for CI)
```

## Modes

**Record a decision being made now.** Gather context and options, help weigh them (the `architecture-style-selection` and `architecture-characteristics` skills supply the trade-offs), then write the ADR. If the user hasn't decided, write it with status `Proposed` or `Request for comments` and list the open question.

**Document an existing architecture.** Find decisions already embodied in the code and docs (style, data ownership, communication, key libraries chosen for a characteristic). Write ADRs for the important ones with status `Accepted`, and mark the justification `Reconstructed: confirm with <who>` where you inferred it. Don't invent business reasons; ask.

**Review ADRs.** Run `lint`, then read for: missing *why*, no business justification, no negative consequences, compliance that nobody runs, decisions the code no longer follows (drift: propose a superseding ADR or a fix), and chains of superseded decisions that point to nothing.

**While coding.** Before changing code in an area, look for ADRs that govern it (search the decisions folder for the component, library or pattern). Follow them. If the change needs to break one, stop and propose a superseding ADR instead of quietly diverging. When you introduce a significant new dependency, pattern or interface, draft an ADR with it.

**Communicating a decision.** Draft a short message for only the people affected: the topic, that it affects them, and the link. Don't paste the decision itself into the message.
