"""Self-checks for SalesClean: compare every figure with the answer key.

Expected values are typed by hand from the answer key.
Only the actual values come from the project functions.
Run it with: python checks.py
"""

from cleaning import clean_row
from main import DATA_FILE, load_rows, process_rows
from reporting import (
    average_paid_order,
    counts_by_status,
    distinct_customers,
    largest_paid_order,
    paid_revenue,
    paid_rows,
    revenue_by_key,
    top_customer,
)

# Build the data once, exactly as main() does.
rows = load_rows(DATA_FILE)
cleaned_rows = [clean_row(row) for row in rows]
valid_rows, rejected_rows = process_rows(cleaned_rows)


def show(label, condition):
    """Print one labelled check, for example 'Valid rows: True'."""
    print(f"{label}: {condition}")


def rounded(totals):
    """Return a copy of a dictionary with every value rounded to 2 decimals."""
    return {key: round(value, 2) for key, value in totals.items()}


# Counts: expected values typed from the answer key.
show("Rows read", len(rows) == 15)
show("Valid rows", len(valid_rows) == 9)
show("Rejected rows", len(rejected_rows) == 6)
show("Paid orders", len(paid_rows(valid_rows)) == 7)

# Money: round to 2 decimals before comparing.
show("Paid revenue", round(paid_revenue(valid_rows), 2) == 11921.50)
show("Average paid order", round(average_paid_order(valid_rows), 2) == 1703.07)

# Largest order, top customer, distinct customers and status counts.
show("Largest paid order", largest_paid_order(valid_rows) == ("T1010", 3700.00))
show("Top customer", top_customer(valid_rows) == ("Salma Nabil", 3700.00))
show("Distinct customers", distinct_customers(valid_rows) == 7)
show("Status counts", counts_by_status(valid_rows) == {"paid": 7, "pending": 1, "refunded": 1})

# Breakdowns: each one adds up to 11921.50.
expected_city = {"Alexandria": 5651.50, "Cairo": 3820.00, "Giza": 2450.00}
expected_month = {"2025-01": 4241.50, "2025-02": 6250.00, "2025-03": 1430.00}
expected_product = {
    "Headphones": 5550.00,
    "Keyboard": 1950.00,
    "Phone Case": 1430.00,
    "Power Bank": 1951.50,
    "USB-C Cable": 600.00,
    "Wireless Mouse": 440.00,
}
show("Revenue by city", rounded(revenue_by_key(valid_rows, "city")) == expected_city)
show("Revenue by month", rounded(revenue_by_key(valid_rows, "month")) == expected_month)
show("Revenue by product", rounded(revenue_by_key(valid_rows, "product")) == expected_product)

# Rejected rows: the row numbers from the answer key.
rejected_numbers = [rejected[0] for rejected in rejected_rows]
show("Rejected row numbers", rejected_numbers == [5, 7, 11, 13, 14, 15])

# Every row read is either valid or rejected: nothing is lost.
show("Valid + rejected = rows read", len(valid_rows) + len(rejected_rows) == len(rows))
