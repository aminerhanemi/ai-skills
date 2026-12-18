# Checklists for what tools can't check

Checklists work for the same reason pilots use them: under time pressure, the obvious steps are the ones that get skipped. They fail when they become long, procedural or full of things a tool could check.

## What belongs on a checklist
- **Yes:** items with no required order, that are error-prone or often forgotten, and that no tool can check.
- **No:** step-by-step procedures (a procedure is not a checklist), tasks that are done often without error, and anything automatable. When an item can be automated (a lint rule, a test, a CI step), automate it and remove it from the list.
- Keep each list short enough to read in a minute. More checklists = fewer get used.
- Don't avoid stating the obvious; the obvious is what gets missed.
- Each item has a reason the team agrees with. Build the list with the team, not for it.
- Spot-check that lists are really used; people tick boxes when rushed.

## Starter: code completion ("definition of done")
Adapt to the project, then delete anything the CI already checks.
- [ ] No swallowed errors or exceptions (every catch handles, logs or rethrows).
- [ ] New code lives with the data and callers it belongs to; no new `utils`/`helpers` bag.
- [ ] No new import breaks a layer or module rule, or creates a cycle.
- [ ] No magic values across modules; names or constants instead.
- [ ] Public functions across module boundaries take named or structured parameters, not long positional lists.
- [ ] Project-specific conventions (naming, logging format, feature flags, translations) followed.
- [ ] Docs or ADR updated if a structural decision changed.

## Starter: unit and functional tests
Add an item every time testing or production finds a bug class the team didn't think to test.
- [ ] Empty, missing and null inputs.
- [ ] Minimum, maximum and just-outside-range values.
- [ ] Special characters, very long text, other languages and scripts.
- [ ] Duplicate or out-of-order events; the same request twice.
- [ ] Failure of each dependency (timeout, error, slow response).
- [ ] Interrupted operations (crash or cancel midway) leave valid state.

## Starter: release
The most volatile list: after every failed deployment, find the root cause and add an item.
- [ ] Configuration changes applied in every environment.
- [ ] New third-party dependencies reviewed (license, security, size).
- [ ] Data or schema migrations written, tested on a copy, and reversible.
- [ ] Backward compatibility of published APIs, file formats and stored data.
- [ ] Rollback path known.
