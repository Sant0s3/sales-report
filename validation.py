"""Validation step for SalesClean: convert numbers and apply the business rules.

validate_row receives a row that clean_row has already cleaned. It either
returns a new dictionary with real numbers, or raises ValueError with a
message that says exactly why the row is rejected.
"""

VALID_STATUSES = {"paid", "pending", "refunded", "cancelled"}


def validate_row(row, seen_ids):
    """Convert and check one cleaned row; return a new validated dictionary.

    seen_ids is the set of transaction IDs already accepted. This function
    only reads it: the caller adds the ID after the row is accepted.
    Raises ValueError with a clear reason when a rule fails.
    """
    valid = dict(row)

    raw_quantity = row["quantity"]
    try:
        quantity = int(raw_quantity)
    except ValueError:
        raise ValueError(f"quantity is not a whole number: {raw_quantity}") from None

    raw_price = row["unit_price"]
    try:
        price = float(raw_price)
    except ValueError:
        raise ValueError(f"price is not a number: {raw_price}") from None

    if not row["customer_name"]:
        raise ValueError("missing customer")
    if quantity <= 0:
        raise ValueError(f"quantity must be positive, got {quantity}")
    if price <= 0:
        raise ValueError(f"price must be positive, got {price}")
    status = row["status"]
    if status not in VALID_STATUSES:
        raise ValueError(f"unknown status: {status}")
    transaction_id = row["transaction_id"]
    if transaction_id in seen_ids:
        raise ValueError(f"duplicate transaction_id: {transaction_id}")

    valid["quantity"] = quantity
    valid["unit_price"] = price
    valid["line_total"] = round(quantity * price, 2)
    return valid


if __name__ == "__main__":
    # Scratch run: try validate_row on four real rows.
    from pathlib import Path
    from cleaning import clean_row
    from main import load_rows

    data_file = Path(__file__).resolve().parent / "data" / "sales_transactions.csv"
    rows = [clean_row(row) for row in load_rows(data_file)]
    for index in (0, 4, 9, 10):
        row_id = rows[index]["transaction_id"]
        try:
            result = validate_row(rows[index], set())
            print(row_id, result["quantity"], result["unit_price"], result["line_total"])
        except ValueError as error:
            print(row_id, "rejected:", error)
