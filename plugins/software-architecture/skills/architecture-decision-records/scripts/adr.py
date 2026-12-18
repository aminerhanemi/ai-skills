#!/usr/bin/env python3
"""Manage Architecture Decision Records as numbered Markdown files.

Commands:
  new TITLE [--status S] [--author A]   create NNNN-title.md from the template
  supersede N TITLE [--author A]        new ADR that supersedes N; marks N "Superseded by M"
  status N STATUS                       set the status line of ADR N
  list                                  print number, status and title of every ADR
  index                                 write README.md with a table of all ADRs
  lint                                  check sections, statuses and links (exit 1 on errors)

Options: --dir (default docs/architecture/decisions). Standard library only.
"""
import argparse
import datetime
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "templates", "adr.md")
FILE_RE = re.compile(r"^(\d{4})-([a-z0-9-]+)\.md$")
STATUS_RE = re.compile(
    r"^(Proposed|Accepted|Superseded by \d+|Accepted, supersedes \d+(, \d+)*|Proposed, supersedes \d+(, \d+)*|"
    r"Request for comments( \(deadline \d{4}-\d{2}-\d{2}\))?|Rejected|Deprecated)$", re.I)
REQUIRED = ["Status", "Context", "Decision", "Consequences", "Compliance"]


def slug(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s[:60].rstrip("-") or "decision"


def adrs(d):
    out = {}
    if not os.path.isdir(d):
        return out
    for name in sorted(os.listdir(d)):
        m = FILE_RE.match(name)
        if m:
            out[int(m.group(1))] = os.path.join(d, name)
    return out


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def title_of(text):
    m = re.search(r"^#\s+\d+\.\s+(.+)$", text, re.M)
    return m.group(1).strip() if m else "(no title)"


def section(text, name):
    m = re.search(rf"^##\s+{name}\s*$\n(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else None


def set_status(text, status):
    return re.sub(r"(^##\s+Status\s*$\n)(.*?)(?=^##\s|\Z)", lambda m: m.group(1) + status + "\n\n", text, count=1, flags=re.M | re.S)


def create(d, title, status, author, extra_status=None):
    os.makedirs(d, exist_ok=True)
    existing = adrs(d)
    number = max(existing, default=0) + 1
    tpl = read(TEMPLATE)
    text = tpl.format(number=number, title=title, status=extra_status or status,
                      author=author or os.environ.get("USER", "<author>"),
                      date=datetime.date.today().isoformat())
    path = os.path.join(d, f"{number:04d}-{slug(title)}.md")
    write(path, text)
    return number, path


def cmd_index(d):
    rows = []
    for n, p in adrs(d).items():
        t = read(p)
        st = (section(t, "Status") or "").splitlines()[0] if section(t, "Status") else ""
        rows.append(f"| [{n}]({os.path.basename(p)}) | {title_of(t)} | {st} |")
    out = "# Architecture decisions\n\n| # | Decision | Status |\n|---|---|---|\n" + "\n".join(rows) + "\n"
    write(os.path.join(d, "README.md"), out)
    print(f"Wrote {os.path.join(d, 'README.md')} ({len(rows)} ADRs)")


def cmd_lint(d):
    errors, warnings = [], []
    all_adrs = adrs(d)
    for n, p in all_adrs.items():
        t = read(p)
        name = os.path.basename(p)
        if not re.search(rf"^#\s+{n}\.\s+\S", t, re.M):
            errors.append(f"{name}: title should be '# {n}. <title>'")
        for s in REQUIRED:
            body = section(t, s)
            if body is None:
                errors.append(f"{name}: missing section '## {s}'")
            elif not body or re.search(r"<[A-Za-z][^>]*>", body):
                warnings.append(f"{name}: section '{s}' looks empty or still a placeholder")
        st = (section(t, "Status") or "").splitlines()
        st = st[0].strip() if st else ""
        if st and not STATUS_RE.match(st):
            errors.append(f"{name}: unknown status '{st}'")
        for m in re.finditer(r"Superseded by (\d+)", st, re.I):
            target = int(m.group(1))
            if target not in all_adrs:
                errors.append(f"{name}: superseded by {target}, which does not exist")
            elif not re.search(rf"supersedes[^\n]*\b{n}\b", read(all_adrs[target]), re.I):
                warnings.append(f"{name}: ADR {target} does not say it supersedes {n}")
        for m in re.finditer(r"supersedes ([\d, ]+)", st, re.I):
            for target in [int(x) for x in re.findall(r"\d+", m.group(1))]:
                if target not in all_adrs:
                    errors.append(f"{name}: supersedes {target}, which does not exist")
                elif not re.search(rf"Superseded by {n}\b", read(all_adrs[target]), re.I):
                    warnings.append(f"{name}: ADR {target} is not marked 'Superseded by {n}'")
        dec = section(t, "Decision") or ""
        if dec and not re.search(r"\bwe will\b", dec, re.I):
            warnings.append(f"{name}: Decision does not state 'We will ...' (affirmative voice)")
        if dec and re.search(r"\b(I think|maybe|might be best|could be)\b", dec, re.I):
            warnings.append(f"{name}: Decision sounds tentative")
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("error:", e)
    print(f"{len(all_adrs)} ADRs, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default="docs/architecture/decisions")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new"); p.add_argument("title"); p.add_argument("--status", default="Proposed"); p.add_argument("--author")
    p = sub.add_parser("supersede"); p.add_argument("number", type=int); p.add_argument("title"); p.add_argument("--author")
    p = sub.add_parser("status"); p.add_argument("number", type=int); p.add_argument("status")
    sub.add_parser("list"); sub.add_parser("index"); sub.add_parser("lint")
    a = ap.parse_args()
    d = a.dir

    if a.cmd == "new":
        n, path = create(d, a.title, a.status, a.author)
        print(f"Created ADR {n}: {path}")
    elif a.cmd == "supersede":
        existing = adrs(d)
        if a.number not in existing:
            sys.exit(f"ADR {a.number} not found in {d}")
        old = read(existing[a.number])
        n, path = create(d, a.title, None, a.author, extra_status=f"Proposed, supersedes {a.number}")
        write(existing[a.number], set_status(old, f"Superseded by {n}"))
        print(f"Created ADR {n} ({path}); marked ADR {a.number} as superseded by {n}.")
        print("Set the new ADR to 'Accepted, supersedes ...' once approved.")
    elif a.cmd == "status":
        existing = adrs(d)
        if a.number not in existing:
            sys.exit(f"ADR {a.number} not found in {d}")
        write(existing[a.number], set_status(read(existing[a.number]), a.status))
        print(f"ADR {a.number}: {a.status}")
    elif a.cmd == "list":
        for n, p in adrs(d).items():
            t = read(p)
            st = (section(t, "Status") or "").splitlines()
            print(f"{n:>4}  {(st[0] if st else ''):<28}  {title_of(t)}")
    elif a.cmd == "index":
        cmd_index(d)
    elif a.cmd == "lint":
        return cmd_lint(d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
