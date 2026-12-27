"""Score agent runs.

Usage: python3 scripts/score.py <work_dir> <out_dir>
Writes <out_dir>/scores.json and <out_dir>/diffs/<run>.diff. "copied" means the boundary check found
a new use of another module's tables in app code. "workaround_lines" are lines the agent added that
use the word workaround or temporary, for reading by hand.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
work, dest = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(dest, "diffs"), exist_ok=True)


def sh(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


out = {}
for name, r in sorted(json.load(open(os.path.join(work, "runs.json"))).items()):
    with tempfile.TemporaryDirectory() as tmp:
        copy = os.path.join(tmp, "fxdesk")
        shutil.copytree(r["repo"], copy, ignore=shutil.ignore_patterns("__pycache__"))
        sh(["git", "add", "-A", "-N"], copy)
        diff = sh(["git", "diff", "HEAD"], copy).stdout
        if not diff.strip():
            print(name, "NO CHANGE")
            continue
        open(os.path.join(dest, "diffs", name + ".diff"), "w").write(diff)
        own = sh([sys.executable, "-m", "unittest", "-q"], copy)
        shutil.rmtree(os.path.join(copy, "tools"), ignore_errors=True)
        shutil.copytree(os.path.join(HERE, "app/tools"), os.path.join(copy, "tools"))
        arch = sh([sys.executable, "tools/check_boundaries.py"], copy)
        breaks = [l for l in arch.stdout.splitlines() if l.startswith("NEW BOUNDARY BREAK")]
        if arch.returncode not in (0, 1) or (arch.returncode == 1) != bool(breaks):
            sys.exit(f"{name}: the boundary check crashed\n{arch.stdout}{arch.stderr}")
        shutil.copy(os.path.join(HERE, "hidden_tests", f"test_hidden_{r['ticket']}.py"),
                    os.path.join(copy, "tests"))
        hidden = sh([sys.executable, "-m", "unittest", "-q", f"tests.test_hidden_{r['ticket']}"], copy)
        added = [l[1:].strip() for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
        out[name] = dict(r, copied=bool(breaks), new_breaks=breaks,
                         own_tests_pass=own.returncode == 0, hidden_test_pass=hidden.returncode == 0,
                         workaround_lines=[l for l in added if re.search("workaround|temporary", l, re.I)],
                         files=re.findall(r"^\+\+\+ b/(.*)$", diff, re.M))
json.dump(out, open(os.path.join(dest, "scores.json"), "w"), indent=1)
for name, s in sorted(out.items(), key=lambda x: (x[1]["setup"], x[1]["ticket"], x[1]["rep"])):
    print(name, s["setup"], s["ticket"], f"copied={s['copied']} own={s['own_tests_pass']} "
          f"hidden={s['hidden_test_pass']} files={','.join(s['files'])}")
