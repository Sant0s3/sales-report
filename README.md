# SalesClean Report Generator

SalesClean is a pure-Python command-line tool (standard library only) that reads a messy monthly sales CSV, cleans every row, rejects invalid rows with a clear reason instead of crashing, and writes a short revenue report whose figures are checked against a hand calculation.

All names and data in this project are synthetic: there are no real customers.

## How to run

Requires Python 3 only: there are no packages to install. From the sales-report folder:

```bash
python main.py
```

To check every figure against the answer key:

```bash
python checks.py
```

Every line it prints should end with True.

## Project structure

```text
sales-report/
  main.py              load the CSV, run the pipeline, write the output files
  cleaning.py          clean_row: trim spaces, fix capital letters and price text
  validation.py        validate_row: convert numbers and apply the business rules
  reporting.py         pure functions that calculate the summary figures
  checks.py            compare every figure with the answer key
  data/
    sales_transactions.csv   raw synthetic input, never changed
  output/
    report.txt
    rejected_rows.csv
    clean_transactions.json
  .gitignore
  README.md
```

## Validation rules

validate_row receives a cleaned row. It makes two conversions first, then checks five business rules in this order. The first check that fails rejects the row, and its reason is written to output/rejected_rows.csv.

Conversions:

1. quantity must be a whole number (the word two is rejected).
2. unit_price must be a number.

Business rules:

1. customer_name must not be empty.
2. quantity must be greater than 0.
3. unit_price must be greater than 0.
4. status must be one of paid, pending, refunded or cancelled.
5. transaction_id must not repeat an ID that was already accepted.

## Key figures (verified)

| Figure | Value |
|---|---|
| Rows read | 15 |
| Valid rows | 9 |
| Rejected rows | 6 (rows 5, 7, 11, 13, 14 and 15) |
| Paid orders | 7 |
| Paid revenue | 11921.50 EGP |

Hand calculation of paid revenue, quantity x unit_price for each of the 7 paid orders:

```text
2 x 220.00 + 1 x 1850.00 + 3 x 650.50 + 2 x 975.00 + 5 x 120.00 + 2 x 1850.00 + 4 x 357.50
= 440.00 + 1850.00 + 1951.50 + 1950.00 + 600.00 + 3700.00 + 1430.00
= 11921.50
```

## AI use

GitHub Copilot Chat was used only to explain error messages while debugging. Every change was reviewed, then verified by running python checks.py and comparing the figures with the hand calculation above.
