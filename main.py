"""SalesClean: read the monthly sales CSV, clean it and write a verified report."""

import csv
import json
from pathlib import Path

from cleaning import clean_row
from validation import validate_row
import reporting

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "sales_transactions.csv"
OUTPUT_DIR = BASE_DIR / "output"


def load_rows(path):
    """Read the CSV file and return a list of raw row dictionaries."""
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def process_rows(cleaned_rows):
    """Split the cleaned rows into valid rows and rejected records."""
    valid_rows = []
    rejected_rows = []
    seen_ids = set()

    for row_number, row in enumerate(cleaned_rows, start=1):
        try:
            valid_row = validate_row(row, seen_ids)
        except ValueError as error:
            rejected_rows.append((row_number, row["transaction_id"], str(error)))
        else:
            valid_rows.append(valid_row)
            # add the ID only after the row passed, so a rejected row cannot block a later one
            seen_ids.add(row["transaction_id"])

    return valid_rows, rejected_rows


def write_report(path, rows_read, valid_rows, rejected_rows):
    """Write report.txt with every summary figure."""
    largest_id, largest_total = reporting.largest_paid_order(valid_rows)
    top_name, top_total = reporting.top_customer(valid_rows)

    lines = [
        "SalesClean report",
        f"Rows read: {rows_read}",
        f"Valid rows: {len(valid_rows)}",
        f"Rejected rows: {len(rejected_rows)}",
        f"Paid orders: {len(reporting.paid_rows(valid_rows))}",
        f"Paid revenue (EGP): {reporting.paid_revenue(valid_rows):.2f}",
        f"Average paid order (EGP): {reporting.average_paid_order(valid_rows):.2f}",
        f"Largest paid order: {largest_id} ({largest_total:.2f} EGP)",
        f"Top customer: {top_name} ({top_total:.2f} EGP)",
        f"Distinct customers: {reporting.distinct_customers(valid_rows)}",
        "",
        "Valid rows by status:",
    ]
    status_counts = reporting.counts_by_status(valid_rows)
    for status in sorted(status_counts):
        lines.append(f"  {status}: {status_counts[status]}")

    for title, field in [("city", "city"), ("month", "month"), ("product", "product")]:
        totals = reporting.revenue_by_key(valid_rows, field)
        lines.append("")
        lines.append(f"Paid revenue by {title} (EGP):")
        for key in sorted(totals):
            lines.append(f"  {key}: {totals[key]:.2f}")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_rejected(path, rejected_rows):
    """Write rejected_rows.csv so the owner can see which source rows to fix."""
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["row_number", "transaction_id", "reason"])
        writer.writerows(rejected_rows)


def write_clean_json(path, valid_rows):
    """Write the valid rows to clean_transactions.json."""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(valid_rows, file, indent=2)


def main():
    """Run the SalesClean pipeline and write the three output files."""
    if not DATA_FILE.exists():
        print(f"Data file not found: {DATA_FILE}")
        return

    rows = load_rows(DATA_FILE)
    cleaned_rows = [clean_row(row) for row in rows]
    valid_rows, rejected_rows = process_rows(cleaned_rows)

    OUTPUT_DIR.mkdir(exist_ok=True)
    write_report(OUTPUT_DIR / "report.txt", len(rows), valid_rows, rejected_rows)
    write_rejected(OUTPUT_DIR / "rejected_rows.csv", rejected_rows)
    write_clean_json(OUTPUT_DIR / "clean_transactions.json", valid_rows)

    print(f"Rows read: {len(rows)}")
    print(f"Valid rows: {len(valid_rows)}")
    print(f"Rejected rows: {len(rejected_rows)}")
    print(f"Paid revenue (EGP): {reporting.paid_revenue(valid_rows):.2f}")
    print("Files written to the output folder")


if __name__ == "__main__":
    main()
