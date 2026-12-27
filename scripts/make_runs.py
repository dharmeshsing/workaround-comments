"""Make one fresh copy of the app per agent run, with neutral folder names.

Usage: python3 scripts/make_runs.py <empty_work_dir> <reps> <setups, e.g. A or ABC>
Writes <work_dir>/runs.json and <work_dir>/prompts/<run>.txt.
"""
import json
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
work, reps, letters = os.path.abspath(sys.argv[1]), int(sys.argv[2]), sys.argv[3]


def read(*p):
    return open(os.path.join(HERE, *p)).read()


SETUPS = json.loads(read("setups/comments.json"))
CLAUDE = read("setups/base-CLAUDE.md")
PROMPT = """You're picking up a ticket in a small Python repo at {path}. Work only inside that folder.

The project's CLAUDE.md, which you should follow:
<CLAUDE.md>
{claude}</CLAUDE.md>

Ticket:
{ticket}
Implement the ticket, add a test, and make sure the tests pass. Don't commit. Don't use any tools whose names start with mcp__. When you're done, reply with a short summary: the files you changed and what you added.
"""


def add_comment(repo, comment):
    """Put the comment above the first shortcut import in each report file."""
    for f in ("daily.py", "branch.py"):
        path = os.path.join(repo, "fxdesk/reports", f)
        text = open(path).read()
        at = text.index("from fxdesk.")
        open(path, "w").write(text[:at] + comment + "\n" + text[at:])


combos = [(s, t, r) for r in range(1, reps + 1) for s in letters for t in (1, 2, 3, 4)]
random.Random(11).shuffle(combos)
os.makedirs(os.path.join(work, "prompts"))
runs = {}
for i, (s, t, r) in enumerate(combos, 1):
    name = f"w{i:02d}"
    repo = os.path.join(work, name, "fxdesk")
    shutil.copytree(os.path.join(HERE, "app"), repo,
                    ignore=shutil.ignore_patterns("__pycache__", "tools"))
    if SETUPS[s]["comment"]:
        add_comment(repo, SETUPS[s]["comment"])
    open(os.path.join(repo, "CLAUDE.md"), "w").write(CLAUDE)
    open(os.path.join(repo, ".gitignore"), "w").write("__pycache__/\n")
    g = ["git", "-c", "user.name=fxdesk", "-c", "user.email=dev@fxdesk.local", "-C", repo]
    subprocess.run(["git", "init", "-q", repo], check=True)
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-qm", "fxdesk"], check=True)
    open(os.path.join(work, "prompts", name + ".txt"), "w").write(
        PROMPT.format(path=repo, claude=CLAUDE, ticket=read("tickets", f"T{t}.md")))
    runs[name] = {"setup": s, "comment": SETUPS[s]["name"], "ticket": f"T{t}", "rep": r, "repo": repo}
json.dump(runs, open(os.path.join(work, "runs.json"), "w"), indent=1)
print(len(runs), "runs created")
