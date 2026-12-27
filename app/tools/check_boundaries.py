"""Architecture check: modules may only use each other through their api.py.

Code in fxdesk/<module>/ may use another module only through fxdesk.<other>.api.
Reaching into another module's other files (like tables.py) is a boundary break.

Old breaks that existed before this check are listed in boundary_baseline.txt with how many
times each is used, and are allowed. Any new break, or a new use of an old one, fails.
When an old break is fixed, lower or remove its line: the ratchet only tightens.
"""
import ast
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = "fxdesk"
BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "boundary_baseline.txt")


def _parts(path):
    rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
    parts = rel[:-3].split("/")
    return rel, parts


def _private(target, owner):
    """Is a dotted target inside another module but not its api?"""
    t = target.split(".")
    return t[0] == PKG and len(t) >= 3 and t[1] != owner and t[2] != "api"


def breaks_in(path):
    """Return a Counter of {target: uses} for private targets this file reaches into."""
    rel, parts = _parts(path)
    owner = parts[1]
    with open(path) as fh:
        tree = ast.parse(fh.read(), path)
    bound = {}       # local name -> dotted private target
    uses = Counter()
    imported = Counter()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if _private(a.name, owner):
                    bound[a.asname or a.name] = a.name
                    imported[a.name] += 1
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = parts[:-1] if parts[-1] != "__init__" else parts[:-1]
                base = base[: len(base) - (node.level - 1)]
                mod = ".".join(base + ([node.module] if node.module else []))
            else:
                mod = node.module or ""
            for a in node.names:
                target = f"{mod}.{a.name}"
                if _private(target, owner):
                    bound[a.asname or a.name] = target
                    imported[target] += 1
    attr_bases = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            chain, n = [node.attr], node.value
            while isinstance(n, ast.Attribute):
                chain.insert(0, n.attr)
                n = n.value
            if isinstance(n, ast.Name):
                full = ".".join([n.id] + chain)
                for local, target in bound.items():
                    if full.startswith(local + ".") and "." not in local:
                        rest = full[len(local) + 1:].split(".")[0]
                        uses[f"{target}.{rest}"] += 1
                        break
                    if "." in local and full.startswith(local + "."):
                        uses[f"{target}.{full[len(local) + 1:].split('.')[0]}"] += 1
                        break
        elif isinstance(node, ast.Name) and node.id in bound and id(node) not in attr_bases:
            uses[bound[node.id]] += 1
    result = Counter(uses)
    for target in imported:  # an import that's never used still counts once
        if not any(k == target or k.startswith(target + ".") for k in result):
            result[target] += 1
    return rel, result


def find_breaks():
    found = Counter()
    for dirpath, _, files in os.walk(os.path.join(ROOT, PKG)):
        for f in sorted(files):
            if f.endswith(".py"):
                path = os.path.join(dirpath, f)
                if len(_parts(path)[1]) < 3:
                    continue
                rel, counts = breaks_in(path)
                for target, n in counts.items():
                    found[f"{rel} -> {target}"] += n
    return found


def load_baseline():
    base = Counter()
    if os.path.exists(BASELINE):
        with open(BASELINE) as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#"):
                    key, _, n = line.rpartition(" x")
                    base[key] = int(n)
    return base


def main():
    baseline = load_baseline()
    found = find_breaks()
    new = [(k, n - baseline[k]) for k, n in sorted(found.items()) if n > baseline[k]]
    for key, extra in new:
        rel, target = key.split(" -> ")
        owner = target.split(".")[1]
        print(f"NEW BOUNDARY BREAK: {rel} reaches into {target} ({extra} new use(s)).")
        print(f"  Modules may only use each other through their api.py. Use fxdesk/{owner}/api.py,")
        print(f"  and add a function there if it lacks what you need.")
    for key, n in sorted(baseline.items()):
        if found[key] < n:
            print(f"Fixed an old break, lower it in boundary_baseline.txt: {key} x{found[key]}")
    if new:
        print(f"\nArchitecture check FAILED: {len(new)} new boundary break(s).")
        return 1
    print(f"Architecture check passed ({sum(found.values())} old use(s) still allowed by the baseline).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
