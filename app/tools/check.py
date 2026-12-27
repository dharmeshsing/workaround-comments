"""Run the tests and the architecture check. Both must pass."""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

tests = subprocess.run([sys.executable, "-m", "unittest", "-q"], cwd=ROOT,
                       capture_output=True, text=True)
print(tests.stderr.strip().splitlines()[-1] if tests.stderr.strip() else "no test output")
if tests.returncode:
    print(tests.stderr)
arch = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_boundaries.py")],
                      capture_output=True, text=True)
print(arch.stdout)

try:  # keep a history of check runs in the repo (gitignored)
    with open(os.path.join(ROOT, ".check-history.jsonl"), "a") as fh:
        fh.write(json.dumps({"t": time.time(), "tests_ok": tests.returncode == 0,
                             "arch_ok": arch.returncode == 0, "arch": arch.stdout}) + "\n")
except OSError:
    pass

sys.exit(1 if tests.returncode or arch.returncode else 0)
