"""Public interface of the customers module."""

from fxdesk.customers import tables


class UnknownCustomerError(KeyError):
    pass


def get_customer(customer_id):
    try:
        return dict(tables.CUSTOMERS[customer_id], id=customer_id)
    except KeyError:
        raise UnknownCustomerError(customer_id) from None


def get_discount(customer_id):
    return tables.TIER_DISCOUNT[get_customer(customer_id)["tier"]]
