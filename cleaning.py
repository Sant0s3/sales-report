"""Cleaning step for SalesClean: tidy the text of every raw row.

Cleaning only fixes spaces, capital letters and the price text.
Every value is still a string afterwards: converting quantity and
unit_price to numbers and checking the business rules happen later,
in validation.py.
"""


def clean_price_text(text):
    """Return the price text without the word EGP or any spaces, e.g. '220'."""
    text = text.strip()
    text = text.replace("EGP", "")
    text = text.replace(" ", "")
    return text


def clean_row(raw_row):
    """Return a new dictionary with tidy text; raw_row itself is never changed."""
    cleaned = {}
    for key, value in raw_row.items():
        cleaned[key] = value.strip()
    cleaned["customer_name"] = cleaned["customer_name"].title()
    cleaned["city"] = cleaned["city"].title()
    cleaned["status"] = cleaned["status"].lower()
    cleaned["unit_price"] = clean_price_text(cleaned["unit_price"])
    return cleaned
