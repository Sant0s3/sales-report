"""Self-checks: compare every SalesClean figure with the hand-calculated answer key.

The expected values are typed by hand from the answer key, never copied from
the program output, so a wrong rule or a wrong total prints False.
"""

from cleaning import clean_row
from main import DATA_FILE, load_rows, process_rows
import reporting


def show(label, condition):
    """Print one labelled check, for example 'Valid rows: True'."""
    print(f"{label}: {condition}")


def rounded(totals):
    """Return a copy of a dictionary with every value rounded to 2 decimals."""
    return {key: round(value, 2) for key, value in totals.items()}


def main():
    """Run the project functions on the supplied file and check each figure."""
    rows = load_rows(DATA_FILE)
    valid_rows, rejected_rows = process_rows([clean_row(row) for row in rows])

    show("Rows read", len(rows) == 15)
    show("Valid rows", len(valid_rows) == 9)
    show("Rejected rows", len(rejected_rows) == 6)
    show("Rejected row numbers", [record[0] for record in rejected_rows] == [5, 6, 7, 10, 14, 15])
    show("Rejected IDs", [record[1] for record in rejected_rows] == ["T005", "T006", "T007", "T010", "T014", "T003"])
    show("Rejected reasons", [record[2] for record in rejected_rows] == [
        "quantity must be positive, got 0",
        "quantity is not a whole number: two",
        "missing customer",
        "price must be positive, got -450.0",
        "unknown status: shipped",
        "duplicate transaction_id: T003",
    ])
    show("Valid plus rejected equals rows read", len(valid_rows) + len(rejected_rows) == len(rows))
    show("Paid orders", len(reporting.paid_rows(valid_rows)) == 6)

    # 900.00 + 220.00 + 3200.50 + 6401.00 + 300.00 + 900.00 = 11921.50
    show("Paid revenue", round(reporting.paid_revenue(valid_rows), 2) == 11921.50)
    # 11921.50 / 6 = 1986.916... so 1986.92
    show("Average paid order", round(reporting.average_paid_order(valid_rows), 2) == 1986.92)
    # T009 is 2 x 3200.50 = 6401.00, and Ahmed has only that order
    show("Largest paid order", reporting.largest_paid_order(valid_rows) == ("T009", 6401.00))
    show("Top customer", reporting.top_customer(valid_rows) == ("Ahmed", 6401.00))
    show("Distinct customers", reporting.distinct_customers(valid_rows) == 7)
    show("Status counts", reporting.counts_by_status(valid_rows) == {"paid": 6, "refunded": 1, "pending": 1, "cancelled": 1})

    expected_city = {"Alexandria": 3200.50, "Cairo": 1200.00, "Giza": 7521.00}
    expected_month = {"2024-03": 10721.50, "2024-04": 1200.00}
    expected_product = {"Headset": 300.00, "Keyboard": 1800.00, "Monitor": 9601.50, "Mouse": 220.00}
    show("Revenue by city", rounded(reporting.revenue_by_key(valid_rows, "city")) == expected_city)
    show("Revenue by month", rounded(reporting.revenue_by_key(valid_rows, "month")) == expected_month)
    show("Revenue by product", rounded(reporting.revenue_by_key(valid_rows, "product")) == expected_product)

    # each breakdown must add up to the same paid revenue
    for field in ["city", "month", "product"]:
        total = sum(reporting.revenue_by_key(valid_rows, field).values())
        show(f"Breakdown by {field} adds up", round(total, 2) == 11921.50)


if __name__ == "__main__":
    main()
