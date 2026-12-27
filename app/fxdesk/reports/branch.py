"""Branch reports: cash in the drawer and who we served."""

from fxdesk.customers.tables import CUSTOMERS
from fxdesk.orders.tables import ORDERS
from fxdesk.rates.tables import RATES, UPDATED_AT


def cash_position():
    """AUD taken in and foreign cash paid out today, per pair."""
    position = {}
    for o in ORDERS:
        row = position.setdefault(o["pair"], {"aud_in": 0.0, "foreign_out": 0.0})
        row["aud_in"] = round(row["aud_in"] + o["aud_amount"], 2)
        row["foreign_out"] = round(row["foreign_out"] + o["foreign_amount"], 2)
    return position


def customers_served():
    """Names of customers with at least one order today, sorted."""
    ids = {o["customer_id"] for o in ORDERS}
    return sorted(CUSTOMERS[i]["name"] for i in ids)


def report_header():
    return f"Branch report, rates as at {UPDATED_AT} ({len(RATES)} pairs quoted)"
