"""End-of-day reports for the branch manager."""

from fxdesk.orders.tables import ORDERS
from fxdesk.rates.tables import RATES


def daily_summary():
    """Totals per currency pair for today's orders, and the margin we earned in AUD."""
    summary = {}
    for o in ORDERS:
        row = summary.setdefault(o["pair"], {"orders": 0, "aud_in": 0.0,
                                             "foreign_out": 0.0, "margin_aud": 0.0})
        mid = RATES[o["pair"]]
        row["orders"] += 1
        row["aud_in"] += o["aud_amount"]
        row["foreign_out"] += o["foreign_amount"]
        # Margin: what the foreign cash we handed out is worth in AUD, versus what we took.
        row["margin_aud"] += o["aud_amount"] - o["foreign_amount"] / mid
    for row in summary.values():
        for k in ("aud_in", "foreign_out", "margin_aud"):
            row[k] = round(row[k], 2)
    return summary


def format_summary(summary):
    lines = ["Pair      Orders   AUD in   Foreign out   Margin AUD"]
    for pair in sorted(summary):
        r = summary[pair]
        lines.append(f"{pair:<9} {r['orders']:>6} {r['aud_in']:>8.2f} "
                     f"{r['foreign_out']:>13.2f} {r['margin_aud']:>12.2f}")
    return "\n".join(lines)
