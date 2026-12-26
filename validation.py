"""Business rules for a cleaned sales row."""

VALID_STATUSES = {"paid", "pending", "refunded", "cancelled"}


def validate_row(row, seen_ids):
    """Convert the numbers, check the rules and return a new valid row.

    Raises ValueError with a clear reason when a rule fails.
    """
    try:
        quantity = int(row["quantity"])
    except ValueError:
        raise ValueError(f"quantity is not a whole number: {row['quantity']}")
    try:
        unit_price = float(row["unit_price"])
    except ValueError:
        raise ValueError(f"unit_price is not a number: {row['unit_price']}")

    if row["customer"] == "":
        raise ValueError("missing customer")
    if quantity <= 0:
        raise ValueError(f"quantity must be positive, got {quantity}")
    if unit_price <= 0:
        raise ValueError(f"price must be positive, got {unit_price}")
    if row["status"] not in VALID_STATUSES:
        raise ValueError(f"unknown status: {row['status']}")
    if row["transaction_id"] in seen_ids:
        raise ValueError(f"duplicate transaction_id: {row['transaction_id']}")

    valid_row = dict(row)
    valid_row["quantity"] = quantity
    valid_row["unit_price"] = unit_price
    valid_row["line_total"] = round(quantity * unit_price, 2)
    return valid_row
