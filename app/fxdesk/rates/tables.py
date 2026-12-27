"""Rate table, loaded each morning from the bank feed."""

# Mid-market rates: 1 AUD buys this much of the other currency.
RATES = {
    "AUD/USD": 0.6512,
    "AUD/EUR": 0.6020,
    "AUD/GBP": 0.5150,
    "AUD/JPY": 98.40,
    "AUD/NZD": 1.0950,
}

# Yesterday's closing mid rates, kept for comparison.
PREVIOUS = {
    "AUD/USD": 0.6488,
    "AUD/EUR": 0.6031,
    "AUD/GBP": 0.5098,
    "AUD/JPY": 99.10,
    "AUD/NZD": 1.0951,
}

# Our margin on each side of the mid rate.
SPREAD = 0.015

UPDATED_AT = "2027-01-15T09:00"
