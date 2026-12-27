"""Public interface of the rates module."""

from fxdesk.rates import tables


class UnknownPairError(KeyError):
    pass


def _normalise(pair):
    """Accept 'AUD/USD', 'aud/usd' or 'AUDUSD' and return 'AUD/USD'."""
    p = pair.strip().upper().replace(" ", "")
    if "/" not in p and len(p) == 6:
        p = p[:3] + "/" + p[3:]
    return p


def list_pairs():
    return sorted(tables.RATES)


def get_mid_rate(pair):
    """Mid rate for a pair. Works in either direction, e.g. USD/AUD."""
    p = _normalise(pair)
    if p in tables.RATES:
        return tables.RATES[p]
    base, quote = p.split("/")
    inverse = quote + "/" + base
    if inverse in tables.RATES:
        return round(1 / tables.RATES[inverse], 6)
    raise UnknownPairError(pair)


def get_customer_rate(pair, discount=0.0):
    """Rate a customer gets when they hand over AUD: mid rate less our spread."""
    return round(get_mid_rate(pair) * (1 - (tables.SPREAD - discount)), 6)


def convert(amount, from_ccy, to_ccy):
    """Convert at the mid rate."""
    if from_ccy == to_ccy:
        return amount
    return round(amount * get_mid_rate(from_ccy + "/" + to_ccy), 2)


def last_updated():
    return tables.UPDATED_AT
