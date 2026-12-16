"""Reporting step for SalesClean: calculate the summary figures.

Every function here only calculates and returns a value.
There is no printing and no file reading: main.py does that.
"""


def paid_rows(rows):
    """Return a new list with only the rows whose status is 'paid'."""
    return [row for row in rows if row["status"] == "paid"]


def paid_revenue(rows):
    """Return the sum of line_total for the paid rows, at full precision."""
    total = 0
    for row in paid_rows(rows):
        total += row["line_total"]
    return total


def average_paid_order(rows):
    """Return the average paid order value, or 0.0 when nothing is paid."""
    paid = paid_rows(rows)
    if not paid:
        return 0.0
    return paid_revenue(rows) / len(paid)


def revenue_by_key(rows, field):
    """Return a dictionary of paid revenue for each value of field, e.g. each city.

    field is a column name such as "city" or "product". The special field
    "month" uses the first 7 characters of the date, e.g. 2025-01.
    """
    totals = {}
    for row in paid_rows(rows):
        if field == "month":
            key = row["date"][:7]
        else:
            key = row[field]
        totals[key] = totals.get(key, 0) + row["line_total"]
    return totals


def largest_paid_order(rows):
    """Return (transaction_id, line_total) of the largest paid order."""
    best_id = None
    best_value = 0
    for row in paid_rows(rows):
        if row["line_total"] > best_value:
            best_id = row["transaction_id"]
            best_value = row["line_total"]
    return best_id, best_value


def revenue_per_customer(rows):
    """Return a dictionary of paid revenue for each customer name."""
    totals = {}
    for row in paid_rows(rows):
        name = row["customer_name"]
        totals[name] = totals.get(name, 0) + row["line_total"]
    return totals


def top_customer(rows):
    """Return (customer_name, paid revenue) of the customer who paid the most."""
    best_name = None
    best_value = 0
    for name, value in revenue_per_customer(rows).items():
        if value > best_value:
            best_name = name
            best_value = value
    return best_name, best_value


def distinct_customers(rows):
    """Return how many different customer names appear in the valid rows."""
    names = {row["customer_name"] for row in rows}
    return len(names)


def counts_by_status(rows):
    """Return a dictionary with how many valid rows have each status."""
    counts = {}
    for row in rows:
        status = row["status"]
        counts[status] = counts.get(status, 0) + 1
    return counts
