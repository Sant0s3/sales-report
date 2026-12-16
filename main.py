"""SalesClean Report Generator: clean a messy sales CSV and write a verified report.

Run it from any folder, e.g. python main.py or python sales-report/main.py.
The output files are always written to the output folder next to this file.
"""
import csv
import json
import sys
from pathlib import Path

import reporting
from cleaning import clean_row
from validation import validate_row

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "sales_transactions.csv"


def load_rows(path):
    """Read the raw sales CSV and return its rows as a list of dictionaries.

    Every value is still a string: cleaning and conversion happen later.
    """
    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


def process_rows(cleaned_rows):
    """Validate every cleaned row.

    Return (valid_rows, rejected_rows). Each rejected record is a tuple:
    (row_number, transaction_id, reason). Row numbers start at 1.
    """
    valid_rows = []
    rejected_rows = []
    seen_ids = set()
    for row_number, row in enumerate(cleaned_rows, start=1):
        try:
            validated = validate_row(row, seen_ids)
            valid_rows.append(validated)
            seen_ids.add(validated["transaction_id"])
        except ValueError as error:
            rejected_rows.append((row_number, row.get("transaction_id", ""), str(error)))
    return valid_rows, rejected_rows


def write_report(path, figures):
    """Write every summary figure to a labelled text report."""
    largest_id, largest_value = figures["largest_paid_order"]
    top_name, top_value = figures["top_customer"]
    lines = [
        "SalesClean Sales Report",
        "=======================",
        f"Rows read: {figures['rows_read']}",
        f"Valid rows: {figures['valid_rows']}",
        f"Rejected rows: {figures['rejected_rows']}",
        f"Paid orders: {figures['paid_orders']}",
        f"Paid revenue (EGP): {figures['paid_revenue']:.2f}",
        f"Average paid order (EGP): {figures['average_paid_order']:.2f}",
        f"Largest paid order: {largest_id} (EGP {largest_value:.2f})",
        f"Top customer: {top_name} (EGP {top_value:.2f})",
        f"Distinct customers: {figures['distinct_customers']}",
        "",
        "Rows by status",
    ]
    status_counts = figures["status_counts"]
    for status in sorted(status_counts):
        lines.append(f"  {status}: {status_counts[status]}")
    sections = [
        ("Paid revenue by city (EGP)", figures["revenue_by_city"]),
        ("Paid revenue by month (EGP)", figures["revenue_by_month"]),
        ("Paid revenue by product (EGP)", figures["revenue_by_product"]),
    ]
    for title, totals in sections:
        lines.append("")
        lines.append(title)
        for key in sorted(totals):
            lines.append(f"  {key}: {totals[key]:.2f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_rejected(path, rejected_rows):
    """Write the rejected rows and their reasons to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["row_number", "transaction_id", "reason"])
        writer.writerows(rejected_rows)


def write_clean_json(path, valid_rows):
    """Write the validated rows to a JSON file, one object per row."""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(valid_rows, file, indent=2)


def main():
    """Run the SalesClean pipeline."""
    try:
        rows = load_rows(DATA_FILE)
    except FileNotFoundError:
        print(f"Error: data file not found: {DATA_FILE}")
        sys.exit(1)

    cleaned_rows = [clean_row(row) for row in rows]
    valid_rows, rejected_rows = process_rows(cleaned_rows)

    figures = {
        "rows_read": len(rows),
        "valid_rows": len(valid_rows),
        "rejected_rows": len(rejected_rows),
        "paid_orders": len(reporting.paid_rows(valid_rows)),
        "paid_revenue": reporting.paid_revenue(valid_rows),
        "average_paid_order": reporting.average_paid_order(valid_rows),
        "revenue_by_city": reporting.revenue_by_key(valid_rows, "city"),
        "revenue_by_month": reporting.revenue_by_key(valid_rows, "month"),
        "revenue_by_product": reporting.revenue_by_key(valid_rows, "product"),
        "largest_paid_order": reporting.largest_paid_order(valid_rows),
        "top_customer": reporting.top_customer(valid_rows),
        "distinct_customers": reporting.distinct_customers(valid_rows),
        "status_counts": reporting.counts_by_status(valid_rows),
    }

    output_dir = BASE_DIR / "output"
    output_dir.mkdir(exist_ok=True)
    write_report(output_dir / "report.txt", figures)
    write_rejected(output_dir / "rejected_rows.csv", rejected_rows)
    write_clean_json(output_dir / "clean_transactions.json", valid_rows)

    print(f"Rows read: {len(rows)}")
    print(f"Valid rows: {figures['valid_rows']}")
    print(f"Rejected rows: {figures['rejected_rows']}")
    print(f"Paid revenue: {figures['paid_revenue']:.2f} EGP")
    print(f"Files written to: {output_dir}")


if __name__ == "__main__":
    main()
