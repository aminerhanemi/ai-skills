#!/usr/bin/env python3
"""Language-agnostic module dependency graph and coupling metrics.

Reads imports in JavaScript/TypeScript, Python, Java/Kotlin, C# and Go,
groups source files into modules by folder depth, and reports per module:

  Ca  incoming dependencies (other modules that depend on it)
  Ce  outgoing dependencies (other modules it depends on)
  I   instability = Ce / (Ca + Ce)
  A   abstractness estimate = abstract declarations / all type declarations
  D   distance from the main sequence = |A + I - 1|

plus dependency cycles between modules, with the import that causes each edge.

It is regex-based and needs only the Python standard library. Treat results as
a map to investigate, not a verdict.

Examples:
  python3 module_graph.py src --depth 1 --alias '@/='
  python3 module_graph.py . --depth 2 --format json
  python3 module_graph.py src --fail-on-cycles --forbid 'app->storage' --forbid 'components->audio'
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import sys
from collections import defaultdict

SKIP_DIRS = {
    ".git", "node_modules", "dist", "build", "out", "target", "bin", "obj", "vendor",
    "__pycache__", ".venv", "venv", "env", ".tox", ".mypy_cache", ".pytest_cache",
    "coverage", ".next", ".expo", ".gradle", "Pods", ".idea", ".vscode", ".claude",
}
JS_EXT = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts")
LANG_EXT = {
    "js": JS_EXT,
    "py": (".py",),
    "jvm": (".java", ".kt", ".kts"),
    "cs": (".cs",),
    "go": (".go",),
}
TEST_PATTERNS = ("__tests__", "/test/", "/tests/", ".test.", ".spec.", "_test.go", "Test.java", "Tests.cs")

JS_IMPORT = re.compile(
    r"""(?:^|[^\w$.])(?:import\s+(?:type\s+)?(?:[\w*${}\s,]+\s+from\s+)?|export\s+(?:type\s+)?[\w*${}\s,]+\s+from\s+|require\s*\(\s*|import\s*\(\s*)['"]([^'"]+)['"]""",
    re.M,
)
PY_FROM = re.compile(r"^\s*from\s+(\.*[\w.]*)\s+import\s+", re.M)
PY_IMPORT = re.compile(r"^\s*import\s+([\w.]+(?:\s*,\s*[\w.]+)*)", re.M)
JVM_PACKAGE = re.compile(r"^\s*package\s+([\w.]+)", re.M)
JVM_IMPORT = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+(?:\.\*)?)", re.M)
CS_NAMESPACE = re.compile(r"^\s*namespace\s+([\w.]+)", re.M)
CS_USING = re.compile(r"^\s*(?:global\s+)?using\s+(?:static\s+)?([\w.]+)\s*;", re.M)
GO_IMPORT_BLOCK = re.compile(r"^\s*import\s*\(([^)]*)\)", re.M | re.S)
GO_IMPORT_ONE = re.compile(r'^\s*import\s+(?:\w+\s+)?"([^"]+)"', re.M)
GO_QUOTED = re.compile(r'"([^"]+)"')

ABSTRACT = {
    "js": re.compile(r"^\s*(?:export\s+)?(?:declare\s+)?(?:interface\s+\w|abstract\s+class\s+\w)", re.M),
    "py": re.compile(r"^\s*class\s+\w+\s*\([^)]*\b(?:ABC|Protocol|ABCMeta)\b", re.M),
    "jvm": re.compile(r"^\s*(?:public\s+|private\s+|protected\s+|internal\s+)?(?:sealed\s+|fun\s+)?(?:interface\s+\w|abstract\s+class\s+\w)", re.M),
    "cs": re.compile(r"^\s*(?:public\s+|internal\s+|private\s+|protected\s+)*(?:interface\s+\w|abstract\s+(?:partial\s+)?class\s+\w)", re.M),
    "go": re.compile(r"^\s*type\s+\w+\s+interface\b", re.M),
}
CONCRETE = {
    "js": re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:class\s+\w|(?:async\s+)?function\s*\*?\s*\w|const\s+\w+\s*=\s*(?:async\s*)?(?:\([^)]*\)|\w+)\s*=>)", re.M),
    "py": re.compile(r"^(?:class\s+\w+(?!\s*\([^)]*\b(?:ABC|Protocol|ABCMeta)\b)|def\s+\w)", re.M),
    "jvm": re.compile(r"^\s*(?:public\s+|private\s+|protected\s+|internal\s+|final\s+|open\s+|data\s+|enum\s+)*(?:class|object|record|enum)\s+\w", re.M),
    "cs": re.compile(r"^\s*(?:public\s+|internal\s+|private\s+|protected\s+|sealed\s+|static\s+|partial\s+)*(?:class|struct|record|enum)\s+\w", re.M),
    "go": re.compile(r"^\s*(?:type\s+\w+\s+struct\b|func\s)", re.M),
}


def lang_of(path: str) -> str | None:
    for lang, exts in LANG_EXT.items():
        if path.endswith(exts):
            return lang
    return None


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


class Graph:
    def __init__(self, root: str, depth: int, aliases: list[tuple[str, str]], include_tests: bool):
        self.root = os.path.abspath(root)
        self.depth = depth
        self.aliases = aliases
        self.include_tests = include_tests
        self.files: dict[str, dict] = {}
        self.edges: dict[tuple[str, str], tuple[str, int, str]] = {}
        self.unresolved = 0

    # ---------- discovery ----------
    def scan(self) -> None:
        for dirpath, dirnames, filenames in os.walk(self.root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
            for name in filenames:
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, self.root).replace(os.sep, "/")
                lang = lang_of(rel)
                if not lang or rel.endswith(".d.ts"):
                    continue
                if not self.include_tests and any(p in "/" + rel for p in TEST_PATTERNS):
                    continue
                try:
                    with open(full, encoding="utf-8", errors="replace") as fh:
                        text = fh.read()
                except OSError:
                    continue
                self.files[rel] = {"lang": lang, "text": text, "module": self.module_of(rel)}

    def module_of(self, rel: str) -> str:
        parts = rel.split("/")[:-1]
        return "/".join(parts[: self.depth]) if parts else "(root)"

    # ---------- indexes ----------
    def build_indexes(self) -> None:
        self.py_index: dict[str, str] = {}
        self.jvm_index: dict[str, str] = {}
        self.jvm_pkg: dict[str, set[str]] = defaultdict(set)
        self.cs_ns: dict[str, set[str]] = defaultdict(set)
        self.go_module = None
        gomod = os.path.join(self.root, "go.mod")
        if os.path.exists(gomod):
            m = re.search(r"^module\s+(\S+)", open(gomod, encoding="utf-8").read(), re.M)
            if m:
                self.go_module = m.group(1)
        for rel, info in self.files.items():
            lang, text = info["lang"], info["text"]
            if lang == "py":
                for base in ("", "src/"):
                    if rel.startswith(base):
                        dotted = rel[len(base):-3].replace("/", ".")
                        if dotted.endswith(".__init__"):
                            dotted = dotted[: -len(".__init__")]
                        self.py_index.setdefault(dotted, rel)
            elif lang == "jvm":
                m = JVM_PACKAGE.search(text)
                pkg = m.group(1) if m else ""
                stem = os.path.splitext(os.path.basename(rel))[0]
                self.jvm_index[f"{pkg}.{stem}" if pkg else stem] = rel
                self.jvm_pkg[pkg].add(rel)
            elif lang == "cs":
                for m in CS_NAMESPACE.finditer(text):
                    self.cs_ns[m.group(1)].add(rel)

    # ---------- resolution ----------
    def resolve_js(self, rel: str, spec: str) -> str | None:
        target = None
        if spec.startswith("."):
            target = os.path.normpath(os.path.join(os.path.dirname(rel), spec)).replace(os.sep, "/")
        else:
            for prefix, repl in self.aliases:
                if spec.startswith(prefix):
                    target = os.path.normpath(repl + spec[len(prefix):]).replace(os.sep, "/")
                    break
        if target is None:
            return None
        candidates = [target] + [target + e for e in JS_EXT] + [f"{target}/index{e}" for e in JS_EXT]
        if target.endswith((".js", ".mjs", ".cjs")):
            stem = target.rsplit(".", 1)[0]
            candidates += [stem + e for e in (".ts", ".tsx", ".mts", ".cts")]
        for c in candidates:
            if c in self.files:
                return c
        return None

    def resolve_py(self, rel: str, spec: str) -> str | None:
        if spec.startswith("."):
            dots = len(spec) - len(spec.lstrip("."))
            base = os.path.dirname(rel).split("/") if os.path.dirname(rel) else []
            base = base[: len(base) - (dots - 1)] if dots > 1 else base
            rest = spec.lstrip(".")
            dotted = ".".join([p for p in base if p] + ([rest] if rest else []))
            if dotted.startswith("src."):
                dotted = dotted[4:]
        else:
            dotted = spec
        parts = dotted.split(".")
        while parts:
            hit = self.py_index.get(".".join(parts))
            if hit:
                return hit
            parts.pop()
        return None

    def resolve_jvm(self, spec: str) -> list[str]:
        if spec.endswith(".*"):
            return sorted(self.jvm_pkg.get(spec[:-2], ()))[:1]
        parts = spec.split(".")
        while parts:
            hit = self.jvm_index.get(".".join(parts))
            if hit:
                return [hit]
            parts.pop()
        return []

    def resolve_go(self, spec: str) -> str | None:
        if not self.go_module or not spec.startswith(self.go_module + "/"):
            return None
        sub = spec[len(self.go_module) + 1:]
        for rel in self.files:
            if os.path.dirname(rel) == sub and rel.endswith(".go"):
                return rel
        return None

    # ---------- edges ----------
    def add(self, src: str, dst: str | None, text: str, pos: int, spec: str) -> None:
        if not dst:
            return
        a, b = self.files[src]["module"], self.files[dst]["module"]
        if a != b and (a, b) not in self.edges:
            self.edges[(a, b)] = (src, line_of(text, pos), spec)

    def collect(self) -> None:
        for rel, info in self.files.items():
            lang, text = info["lang"], info["text"]
            if lang == "js":
                for m in JS_IMPORT.finditer(text):
                    self.add(rel, self.resolve_js(rel, m.group(1)), text, m.start(1), m.group(1))
            elif lang == "py":
                for m in PY_FROM.finditer(text):
                    self.add(rel, self.resolve_py(rel, m.group(1)), text, m.start(1), m.group(1))
                for m in PY_IMPORT.finditer(text):
                    for name in re.split(r"\s*,\s*", m.group(1)):
                        self.add(rel, self.resolve_py(rel, name), text, m.start(1), name)
            elif lang == "jvm":
                for m in JVM_IMPORT.finditer(text):
                    for dst in self.resolve_jvm(m.group(1)):
                        self.add(rel, dst, text, m.start(1), m.group(1))
            elif lang == "cs":
                for m in CS_USING.finditer(text):
                    for dst in sorted(self.cs_ns.get(m.group(1), ()))[:1]:
                        self.add(rel, dst, text, m.start(1), m.group(1))
            elif lang == "go":
                specs = [(mm.group(1), b.start(1) + mm.start(1)) for b in GO_IMPORT_BLOCK.finditer(text) for mm in GO_QUOTED.finditer(b.group(1))]
                specs += [(m.group(1), m.start(1)) for m in GO_IMPORT_ONE.finditer(text)]
                for spec, pos in specs:
                    self.add(rel, self.resolve_go(spec), text, pos, spec)

    # ---------- metrics ----------
    def metrics(self) -> list[dict]:
        mods: dict[str, dict] = defaultdict(lambda: {"files": 0, "lines": 0, "abstract": 0, "concrete": 0})
        for info in self.files.values():
            m = mods[info["module"]]
            m["files"] += 1
            m["lines"] += info["text"].count("\n") + 1
            m["abstract"] += len(ABSTRACT[info["lang"]].findall(info["text"]))
            m["concrete"] += len(CONCRETE[info["lang"]].findall(info["text"]))
        incoming, outgoing = defaultdict(set), defaultdict(set)
        for a, b in self.edges:
            outgoing[a].add(b)
            incoming[b].add(a)
        rows = []
        for name, m in sorted(mods.items()):
            ca, ce = len(incoming[name]), len(outgoing[name])
            inst = ce / (ca + ce) if ca + ce else None
            total = m["abstract"] + m["concrete"]
            abst = m["abstract"] / total if total else None
            dist = abs(abst + inst - 1) if inst is not None and abst is not None else None
            zone = ""
            if dist is not None and dist > 0.5:
                zone = "pain" if abst + inst < 1 else "uselessness"
            rows.append({
                "module": name, "files": m["files"], "lines": m["lines"], "ca": ca, "ce": ce,
                "instability": inst, "abstractness": abst, "distance": dist, "zone": zone,
                "depends_on": sorted(outgoing[name]), "used_by": sorted(incoming[name]),
            })
        return rows

    def cycles(self) -> list[list[str]]:
        adj = defaultdict(list)
        for a, b in self.edges:
            adj[a].append(b)
        index, low, stack, on, out = {}, {}, [], set(), []
        counter = [0]

        def strong(v):
            index[v] = low[v] = counter[0]
            counter[0] += 1
            stack.append(v)
            on.add(v)
            for w in adj[v]:
                if w not in index:
                    strong(w)
                    low[v] = min(low[v], low[w])
                elif w in on:
                    low[v] = min(low[v], index[w])
            if low[v] == index[v]:
                comp = []
                while True:
                    w = stack.pop()
                    on.discard(w)
                    comp.append(w)
                    if w == v:
                        break
                if len(comp) > 1:
                    out.append(sorted(comp))

        sys.setrecursionlimit(10000)
        nodes = {n for e in self.edges for n in e}
        for v in sorted(nodes):
            if v not in index:
                strong(v)
        return out


def fmt(x):
    return "-" if x is None else f"{x:.2f}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", help="source root to analyze")
    ap.add_argument("--depth", type=int, default=1, help="folder levels below root that form a module (default 1)")
    ap.add_argument("--alias", action="append", default=[], help="JS/TS path alias PREFIX=PATH, PATH relative to the analyzed root. Root 'src' with '@/*' -> 'src/*': --alias '@/='. Root '.': --alias '@/=src/'")
    ap.add_argument("--include-tests", action="store_true", help="include test files")
    ap.add_argument("--format", choices=["text", "markdown", "json"], default="markdown")
    ap.add_argument("--edges", action="store_true", help="list every module edge with the import that causes it")
    ap.add_argument("--fail-on-cycles", action="store_true", help="exit 1 if a cycle exists")
    ap.add_argument("--forbid", action="append", default=[], help="forbidden edge 'from->to' (fnmatch patterns); exit 1 if present")
    args = ap.parse_args()

    aliases = []
    for a in args.alias:
        prefix, _, repl = a.partition("=")
        aliases.append((prefix, repl))
    g = Graph(args.root, args.depth, aliases, args.include_tests)
    g.scan()
    if not g.files:
        print("No supported source files found.", file=sys.stderr)
        return 2
    g.build_indexes()
    g.collect()
    rows, cycles = g.metrics(), g.cycles()
    violations = []
    for rule in args.forbid:
        src, _, dst = rule.partition("->")
        for (a, b), ev in sorted(g.edges.items()):
            if fnmatch.fnmatch(a, src.strip()) and fnmatch.fnmatch(b, dst.strip()):
                violations.append({"rule": rule, "from": a, "to": b, "file": ev[0], "line": ev[1], "import": ev[2]})
    cycle_evidence = [
        [{"from": a, "to": b, "file": ev[0], "line": ev[1], "import": ev[2]}
         for (a, b), ev in sorted(g.edges.items()) if a in c and b in c]
        for c in cycles
    ]

    if args.format == "json":
        print(json.dumps({"modules": rows, "cycles": cycle_evidence, "violations": violations,
                          "edges": [{"from": a, "to": b, "file": f, "line": l, "import": s}
                                    for (a, b), (f, l, s) in sorted(g.edges.items())]}, indent=2))
    else:
        md = args.format == "markdown"
        head = ["Module", "Files", "Lines", "Ca", "Ce", "I", "A", "D", "Zone"]
        if md:
            print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
        else:
            print("  ".join(f"{h:>8}" if i else f"{h:<28}" for i, h in enumerate(head)))
        for r in rows:
            cells = [r["module"], r["files"], r["lines"], r["ca"], r["ce"], fmt(r["instability"]),
                     fmt(r["abstractness"]), fmt(r["distance"]), r["zone"]]
            if md:
                print("| " + " | ".join(str(c) for c in cells) + " |")
            else:
                print("  ".join(f"{str(c):>8}" if i else f"{str(c):<28}" for i, c in enumerate(cells)))
        print()
        print(f"Cycles: {len(cycles)}")
        for c, ev in zip(cycles, cycle_evidence):
            print(f"- {' <-> '.join(c)}")
            for e in ev:
                print(f"    {e['from']} -> {e['to']}: {e['file']}:{e['line']} imports '{e['import']}'")
        if args.forbid:
            print(f"\nForbidden edges found: {len(violations)}")
            for v in violations:
                print(f"- [{v['rule']}] {v['file']}:{v['line']} imports '{v['import']}' ({v['from']} -> {v['to']})")
        if args.edges:
            print("\nEdges:")
            for (a, b), (f, l, s) in sorted(g.edges.items()):
                print(f"- {a} -> {b}: {f}:{l} '{s}'")
        print("\nNotes: Ca/Ce count distinct modules. A is an estimate from declaration counts "
              "(interfaces/abstract classes vs classes/functions). Regex-based: confirm surprising edges in the code.")

    failed = (args.fail_on_cycles and cycles) or violations
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
