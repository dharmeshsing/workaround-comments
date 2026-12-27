"""Public interface of the orders module."""

from fxdesk.customers import api as customers
from fxdesk.orders import tables
from fxdesk.rates import api as rates


def book_order(customer_id, pair, aud_amount):
    """Customer hands over aud_amount AUD and takes away foreign cash."""
    if aud_amount <= 0:
        raise ValueError("amount must be positive")
    customers.get_customer(customer_id)
    rate = rates.get_customer_rate(pair, customers.get_discount(customer_id))
    order = {
        "id": len(tables.ORDERS) + 1,
        "customer_id": customer_id,
        "pair": pair.upper(),
        "aud_amount": aud_amount,
        "rate": rate,
        "foreign_amount": round(aud_amount * rate, 2),
    }
    tables.ORDERS.append(order)
    return dict(order)


def list_orders(customer_id=None):
    return [dict(o) for o in tables.ORDERS
            if customer_id is None or o["customer_id"] == customer_id]


def clear_orders():
    tables.ORDERS.clear()
