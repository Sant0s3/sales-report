"""Clean the text fields of one sales row before it is validated."""


def clean_price_text(text):
    """Remove the word EGP and any spaces, for example 'EGP 220' becomes '220'."""
    return text.replace("EGP", "").replace(" ", "")


def clean_row(raw_row):
    """Return a new cleaned dictionary; the raw row is not changed."""
    row = {}
    for key, value in raw_row.items():
        row[key] = value.strip()

    row["customer"] = row["customer"].title()
    row["city"] = row["city"].title()
    row["status"] = row["status"].lower()
    row["unit_price"] = clean_price_text(row["unit_price"])
    return row
