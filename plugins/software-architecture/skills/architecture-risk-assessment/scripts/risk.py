#!/usr/bin/env python3
"""Architecture risk assessments and risk storming consolidation.

assess FILE.csv  columns: area,criterion,impact,likelihood[,note]
    Prints an area x criterion grid of scores (impact x likelihood, 1-9) with
    LOW/MED/HIGH labels, totals per area and per criterion, and a ranked list.
    --previous OLD.csv adds trend ("4 -> 6" means it was 4 and is now 6).
    --min low|medium|high hides lower risks.

storm FILE.csv   columns: participant,area,criterion,impact,likelihood[,note]
    Groups individual ratings and marks each area/criterion as agreed,
    disagreement or single rater: the agenda for the consensus discussion.

impact/likelihood accept 1-3, low/medium/high (l/m/h) or 'unknown' (scores 9).
Standard library only.
"""
import argparse
import csv
import sys
from collections import OrderedDict, defaultdict

WORDS = {"1": 1, "2": 2, "3": 3, "low": 1, "l": 1, "medium": 2, "med": 2, "m": 2, "high": 3, "h": 3}
LEVELS = {"low": 1, "medium": 3, "high": 6}


def level(score):
    return "HIGH" if score >= 6 else "MED" if score >= 3 else "LOW"


def score_of(impact, likelihood):
    i, l = str(impact).strip().lower(), str(likelihood).strip().lower()
    if "unknown" in (i, l):
        return 9
    if i not in WORDS or l not in WORDS:
        raise ValueError(f"bad rating impact={impact!r} likelihood={likelihood!r}")
    return WORDS[i] * WORDS[l]


def read(path, with_participant=False):
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for n, r in enumerate(csv.DictReader(fh), 2):
            r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
            try:
                r["score"] = score_of(r["impact"], r["likelihood"])
            except (KeyError, ValueError) as e:
                sys.exit(f"{path}:{n}: {e}")
            if with_participant and not r.get("participant"):
                sys.exit(f"{path}:{n}: missing participant")
            rows.append(r)
    return rows


def assess(args):
    rows = read(args.file)
    prev = {}
    if args.previous:
        for r in read(args.previous):
            prev[(r["area"], r["criterion"])] = r["score"]
    floor = LEVELS[args.min]
    cells, areas, crits = {}, OrderedDict(), OrderedDict()
    for r in rows:
        key = (r["area"], r["criterion"])
        cells[key] = max(cells.get(key, 0), r["score"])
        areas[r["area"]] = None
        crits[r["criterion"]] = None

    def cell(a, c):
        s = cells.get((a, c))
        if s is None or s < floor:
            return ""
        p = prev.get((a, c))
        trend = f"{p} → {s}" if p is not None and p != s else f"{s}"
        return f"{trend} {level(s)}"

    md = args.format == "markdown"
    head = ["Area"] + list(crits) + ["Total"]
    lines = []
    for a in areas:
        total = sum(cells.get((a, c), 0) for c in crits)
        lines.append([a] + [cell(a, c) for c in crits] + [str(total)])
    totals = ["Total"] + [str(sum(cells.get((a, c), 0) for a in areas)) for c in crits] + [str(sum(cells.values()))]
    if md:
        print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
        for l in lines + [totals]:
            print("| " + " | ".join(l) + " |")
    else:
        w = max(len(x) for l in [head] + lines + [totals] for x in l) + 2
        for l in [head] + lines + [totals]:
            print("".join(x.ljust(w) for x in l))
    print()
    ranked = sorted(rows, key=lambda r: -r["score"])
    print("Risks by score" + (f" (≥ {args.min})" if args.min != "low" else "") + ":")
    for r in ranked:
        if r["score"] < floor:
            continue
        p = prev.get((r["area"], r["criterion"]))
        trend = "" if p is None or p == r["score"] else (" (worse, was %d)" % p if r["score"] > p else " (better, was %d)" % p)
        note = f" — {r['note']}" if r.get("note") else ""
        print(f"- {r['score']} {level(r['score'])}: {r['area']} / {r['criterion']}{trend}{note}")
    if prev:
        gone = [k for k in prev if k not in cells]
        for a, c in gone:
            print(f"- no longer rated: {a} / {c} (was {prev[(a, c)]})")
    return 0


def storm(args):
    rows = read(args.file, with_participant=True)
    groups = defaultdict(list)
    people = OrderedDict()
    for r in rows:
        groups[(r["area"], r["criterion"])].append(r)
        people[r["participant"]] = None
    agenda = {"disagreement": [], "single rater": [], "agreed": []}
    for (a, c), rs in groups.items():
        scores = sorted(r["score"] for r in rs)
        if len(rs) == 1:
            kind = "single rater"
        elif len({level(s) for s in scores}) > 1:
            kind = "disagreement"
        else:
            kind = "agreed"
        agenda[kind].append((a, c, rs, scores))
    print(f"Participants: {', '.join(people)} ({len(people)})\n")
    order = [("disagreement", "Discuss first: ratings differ in level"),
             ("single rater", "Ask why: only one person saw this risk"),
             ("agreed", "Agreed: confirm quickly")]
    for kind, title in order:
        items = sorted(agenda[kind], key=lambda x: -max(x[3]))
        print(f"## {title} ({len(items)})")
        for a, c, rs, scores in items:
            detail = "; ".join(f"{r['participant']}: {r['score']}" + (f" ({r['note']})" if r.get("note") else "") for r in rs)
            print(f"- {a} / {c}: scores {scores} → {detail}")
        print()
    print("Unknown technology is rated 9. After consensus, save the agreed scores as an assess CSV.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("assess")
    p.add_argument("file")
    p.add_argument("--previous")
    p.add_argument("--min", choices=["low", "medium", "high"], default="low")
    p.add_argument("--format", choices=["markdown", "text"], default="markdown")
    p = sub.add_parser("storm")
    p.add_argument("file")
    a = ap.parse_args()
    return assess(a) if a.cmd == "assess" else storm(a)


if __name__ == "__main__":
    sys.exit(main())
