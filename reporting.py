"""Summary calculations. These functions only calculate, they do not print or read files."""


def paid_rows(rows):
    """Return only the rows with status paid."""
    return [row for row in rows if row["status"] == "paid"]


def paid_revenue(rows):
    """Return the total line_total of the paid rows."""
    total = 0
    for row in paid_rows(rows):
        total = total + row["line_total"]
    return total


def average_paid_order(rows):
    """Return the average paid order value, or 0 when there are no paid rows."""
    paid = paid_rows(rows)
    if len(paid) == 0:
        return 0
    return paid_revenue(rows) / len(paid)


def revenue_by_key(rows, field):
    """Return paid revenue per value of field, for example per city or product.

    The field 'month' uses the first 7 characters of the date.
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
    """Return (transaction_id, line_total) of the biggest paid order."""
    best_id = None
    best_total = 0
    for row in paid_rows(rows):
        if row["line_total"] > best_total:
            best_id = row["transaction_id"]
            best_total = row["line_total"]
    return best_id, best_total


def top_customer(rows):
    """Return (customer, revenue) of the customer with the most paid revenue."""
    per_customer = revenue_by_key(rows, "customer")
    best_name = None
    best_total = 0
    for name, total in per_customer.items():
        if total > best_total:
            best_name = name
            best_total = total
    return best_name, best_total


def distinct_customers(rows):
    """Return how many different customers appear in the valid rows."""
    return len({row["customer"] for row in rows})


def counts_by_status(rows):
    """Return the number of valid rows for each status."""
    counts = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    return counts
