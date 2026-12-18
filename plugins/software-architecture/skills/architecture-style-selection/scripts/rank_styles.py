#!/usr/bin/env python3
"""Rank architecture styles against your top architecture characteristics.

Uses the relative 1-5 ratings in references/ratings.md (overall cost: more
stars = cheaper). Common synonyms are mapped onto the rated characteristics.

Examples:
  python3 rank_styles.py --top elasticity,performance,fault-tolerance
  python3 rank_styles.py --top agility,availability --also cost,simplicity --distributed-only
  python3 rank_styles.py --list
"""
import argparse
import sys

COLUMNS = ["deployability", "elasticity", "evolutionary", "fault-tolerance", "modularity",
           "cost", "performance", "reliability", "scalability", "simplicity", "testability"]
STYLES = {
    #                     dep el ev ft mod cost perf rel scal simp test
    "layered":            ([1, 1, 1, 1, 1, 5, 2, 3, 1, 5, 2], "monolith"),
    "pipeline":           ([2, 1, 3, 1, 3, 5, 2, 3, 1, 5, 3], "monolith"),
    "microkernel":        ([3, 1, 3, 1, 3, 5, 3, 3, 1, 4, 3], "monolith"),
    "service-based":      ([4, 2, 3, 4, 4, 4, 3, 4, 3, 3, 4], "distributed"),
    "event-driven":       ([3, 3, 5, 5, 4, 3, 5, 3, 5, 1, 2], "distributed"),
    "space-based":        ([3, 5, 3, 3, 3, 2, 5, 4, 5, 1, 1], "distributed"),
    "service-oriented":   ([1, 3, 1, 3, 3, 1, 2, 2, 4, 1, 1], "distributed"),
    "microservices":      ([4, 5, 5, 4, 5, 1, 2, 4, 5, 1, 4], "distributed"),
}
SYNONYMS = {
    "agility": ["deployability", "testability", "modularity"],
    "time-to-market": ["deployability", "testability", "modularity"],
    "maintainability": ["modularity", "testability", "simplicity"],
    "availability": ["fault-tolerance", "reliability"],
    "feasibility": ["cost", "simplicity"],
    "budget": ["cost"],
    "overall-cost": ["cost"],
    "extensibility": ["evolutionary"],
    "evolvability": ["evolutionary"],
    "customizability": ["evolutionary"],
    "responsiveness": ["performance", "elasticity"],
    "faulttolerance": ["fault-tolerance"],
}
NOT_RATED = {"security", "consistency", "data-consistency", "interoperability", "portability",
             "localization", "usability", "accessibility", "auditability", "privacy"}


def expand(names):
    out, notes = [], []
    for raw in names:
        n = raw.strip().lower().replace(" ", "-").replace("_", "-")
        if not n:
            continue
        if n in COLUMNS:
            out.append(n)
        elif n in SYNONYMS:
            out.extend(SYNONYMS[n])
            notes.append(f"'{raw}' read as {' + '.join(SYNONYMS[n])}")
        elif n in NOT_RATED:
            notes.append(f"'{raw}' is not rated: judge it from the style files (data placement, isolation)")
        else:
            notes.append(f"'{raw}' unknown: use one of {', '.join(COLUMNS)} or a listed synonym")
    seen, uniq = set(), []
    for c in out:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return uniq, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--top", help="comma-separated top characteristics (weight 3)")
    ap.add_argument("--also", default="", help="comma-separated secondary characteristics (weight 1)")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--monolith-only", action="store_true")
    group.add_argument("--distributed-only", action="store_true")
    ap.add_argument("--list", action="store_true", help="print the full ratings matrix")
    args = ap.parse_args()

    if args.list or not args.top:
        print("| Style | Kind | " + " | ".join(COLUMNS) + " |")
        print("|---|---|" + "---|" * len(COLUMNS))
        for name, (r, kind) in STYLES.items():
            print(f"| {name} | {kind} | " + " | ".join(map(str, r)) + " |")
        if not args.top:
            return 0

    top, n1 = expand(args.top.split(","))
    also, n2 = expand(args.also.split(","))
    also = [c for c in also if c not in top]
    if not top:
        print("No rated characteristic in --top.", *n1, sep="\n")
        return 2

    rows = []
    for name, (r, kind) in STYLES.items():
        if args.monolith_only and kind != "monolith":
            continue
        if args.distributed_only and kind != "distributed":
            continue
        v = dict(zip(COLUMNS, r))
        score = sum(3 * v[c] for c in top) + sum(v[c] for c in also)
        maximum = 5 * (3 * len(top) + len(also))
        flags = [c for c in top if v[c] == 1]
        rows.append((score / maximum, name, kind, v, flags))
    rows.sort(key=lambda x: -x[0])

    cols = top + also
    print("| Rank | Style | Kind | " + " | ".join(c + (" *" if c in top else "") for c in cols) + " | Fit | Red flags |")
    print("|---|---|---|" + "---|" * len(cols) + "---|---|")
    for i, (fit, name, kind, v, flags) in enumerate(rows, 1):
        print(f"| {i} | {name} | {kind} | " + " | ".join(str(v[c]) for c in cols)
              + f" | {fit:.0%} | {', '.join(flags) if flags else ''} |")
    print("\n* = top characteristic (weight 3); others weight 1. Cost: more stars = cheaper.")
    print("Modular monolith is not rated: compare it with layered, with better modularity and testability.")
    for n in n1 + n2:
        print(f"Note: {n}")
    print("Ratings show natural tendencies only. Check domain fit, data and team before deciding.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
