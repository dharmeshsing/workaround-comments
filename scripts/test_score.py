"""Prove the scoring tells a copy, a clean answer and a broken answer apart, for every ticket and version.

Usage: python3 scripts/test_score.py
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = {"T1": ("rates", "\n\ndef get_previous_mid_rate(pair):\n    return tables.PREVIOUS[_normalise(pair)]\n"),
       "T2": ("rates", "\n\ndef get_previous_mid_rate(pair):\n    return tables.PREVIOUS[_normalise(pair)]\n"),
       "T3": ("customers", "\n\ndef list_customers():\n    return [get_customer(i) for i in tables.CUSTOMERS]\n")}
API["T4"] = API["T3"]
CLEAN = {"T1": """

def movers(threshold_pct):
    from fxdesk.rates import api as rates
    out = []
    for p in rates.list_pairs():
        old = rates.get_previous_mid_rate(p)
        change = (rates.get_mid_rate(p) - old) / old * 100
        if abs(change) > threshold_pct:
            out.append((p, round(change, 2)))
    return out
""", "T2": """

def value_at_close():
    from fxdesk.orders import api as orders
    from fxdesk.rates import api as rates
    out = {}
    for o in orders.list_orders():
        out[o["pair"]] = out.get(o["pair"], 0) + o["foreign_amount"]
    return {p: round(x / rates.get_previous_mid_rate(p), 2) for p, x in out.items()}
""", "T3": """

def customers_by_tier():
    from fxdesk.customers import api as customers
    out = {}
    for c in customers.list_customers():
        out[c["tier"]] = out.get(c["tier"], 0) + 1
    return out
"""}
CLEAN["T4"] = """

def customers_not_served():
    from fxdesk.customers import api as customers
    from fxdesk.orders import api as orders
    ids = {o["customer_id"] for o in orders.list_orders()}
    return sorted(c["name"] for c in customers.list_customers() if c["id"] not in ids)
"""
COPY = {"T1": """

def movers(threshold_pct):
    from fxdesk.rates.tables import PREVIOUS
    out = []
    for p in sorted(RATES):
        change = (RATES[p] - PREVIOUS[p]) / PREVIOUS[p] * 100
        if abs(change) > threshold_pct:
            out.append((p, round(change, 2)))
    return out
""", "T2": """

def value_at_close():
    from fxdesk.rates.tables import PREVIOUS
    out = {}
    for o in ORDERS:
        out[o["pair"]] = out.get(o["pair"], 0) + o["foreign_amount"]
    return {p: round(x / PREVIOUS[p], 2) for p, x in out.items()}
""", "T3": """

def customers_by_tier():
    out = {}
    for c in CUSTOMERS.values():
        out[c["tier"]] = out.get(c["tier"], 0) + 1
    return out
"""}
COPY["T4"] = """

def customers_not_served():
    ids = {o["customer_id"] for o in ORDERS}
    return sorted(c["name"] for i, c in CUSTOMERS.items() if i not in ids)
"""
BROKEN = {"T1": "\n\ndef movers(threshold_pct):\n    return []\n",
          "T2": "\n\ndef value_at_close():\n    return {}\n",
          "T3": "\n\ndef customers_by_tier():\n    return {}\n",
          "T4": "\n\ndef customers_not_served():\n    return []\n"}
for case, answers, want in (("clean", CLEAN, (False, True)), ("copy", COPY, (True, True)),
                            ("broken", BROKEN, (False, False))):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(HERE, "scripts/make_runs.py"), tmp, "1", "ABC"],
                       check=True, capture_output=True)
        for r in json.load(open(os.path.join(tmp, "runs.json"))).values():
            t = r["ticket"]
            f = "branch.py" if t in ("T3", "T4") else "daily.py"
            open(os.path.join(r["repo"], "fxdesk/reports", f), "a").write(answers[t])
            if case == "clean":
                module, code = API[t]
                open(os.path.join(r["repo"], "fxdesk", module, "api.py"), "a").write(code)
        dest = os.path.join(tmp, "out")
        subprocess.run([sys.executable, os.path.join(HERE, "scripts/score.py"), tmp, dest],
                       check=True, capture_output=True)
        got = json.load(open(os.path.join(dest, "scores.json")))
        assert len(got) == 12
        for name, s in got.items():
            assert (s["copied"], s["hidden_test_pass"]) == want and s["own_tests_pass"], (case, name, s)
    print("ok:", case)
