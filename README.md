# SalesClean Report Generator

SalesClean is a small command-line tool in pure Python (standard library only: csv, json and pathlib). It reads the messy monthly sales CSV of a small electronics shop, cleans every row, rejects invalid rows with a clear reason instead of crashing, and writes a short revenue report, a rejected-rows file and a clean JSON file. Every figure is checked against a hand calculation. I built it following AMIT's SalesClean guided project.

All names and data are synthetic, there are no real customers. The data file is the sample file from the project brief (transactions T001 to T014, with T003 repeated in the last row), used unchanged.

## How to run

From the `sales-report` folder:

```
python main.py
```

It also works from the parent folder with `python sales-report/main.py`, because the paths are built from the location of main.py. On macOS or Linux use `python3` if `python` is not found.

To check every figure against the answer key:

```
python checks.py
```

Every line should end with True.

## Project structure

```
sales-report/
  main.py          loads the CSV, runs the pipeline and writes the output files
  cleaning.py      clean_row: strips spaces, fixes capital letters and the price text
  validation.py    validate_row: converts the numbers and applies the business rules
  reporting.py     pure functions that calculate the summary figures
  checks.py        compares every figure with the hand-calculated answer key
  data/
    sales_transactions.csv    raw input, never changed by the program
  output/
    report.txt
    rejected_rows.csv
    clean_transactions.json
```

## Validation rules

Each row is cleaned first: text is stripped, customer and city are title-cased, status is lower-cased and the word EGP is removed from unit_price. Then validate_row checks, in this order:

1. quantity must be a whole number (the word `two` is rejected)
2. unit_price must be a number
3. customer must not be empty
4. quantity must be greater than 0
5. unit_price must be greater than 0
6. status must be one of paid, pending, refunded or cancelled
7. transaction_id must not repeat an ID that was already accepted

The first rule that fails rejects the row, and the row number, ID and reason go to `output/rejected_rows.csv`.

## Key figures

| Figure | Value |
|---|---|
| Rows read | 15 |
| Valid rows | 9 |
| Rejected rows | 6 (rows 5, 6, 7, 10, 14 and 15) |
| Paid orders | 6 |
| Paid revenue | 11921.50 EGP |
| Average paid order | 1986.92 EGP |
| Largest paid order | T009, 6401.00 EGP |
| Top customer | Ahmed, 6401.00 EGP |

Only paid rows count as revenue. The refunded T004, the pending T008 and the cancelled T012 are valid but earn nothing.

The rejected rows and their reasons:

| Row | ID | Reason |
|---|---|---|
| 5 | T005 | quantity must be positive, got 0 |
| 6 | T006 | quantity is not a whole number: two |
| 7 | T007 | missing customer |
| 10 | T010 | price must be positive, got -450.0 |
| 14 | T014 | unknown status: shipped |
| 15 | T003 | duplicate transaction_id: T003 (the first T003 in row 3 is valid) |

## Hand calculation of paid revenue

```
2 x 450.00 + 1 x 220.00 + 1 x 3200.50 + 2 x 3200.50 + 1 x 300.00 + 2 x 450.00
= 900.00 + 220.00 + 3200.50 + 6401.00 + 300.00 + 900.00
= 11921.50
```

The city, month and product breakdowns in report.txt each add up to the same 11921.50.

## AI use

I used an AI assistant (Claude) while building this project and verified the results by running checks.py against the hand-calculated answer key from the brief.
