# SWYNEX-Clean-transaction-records

**SWYNEX Data Analyst Internship · Task 01: Clean transaction records**

**Prepared by:** Vasumitta Raja · **Intern ID:** SWX-2026-005098
Simulated retail profitability project. All data is **synthetic practice data** supplied by SWYNEX. It is not real customer data.

![Summary](output/evidence/summary.png)

## Result at a glance

| Item | Value |
|---|---|
| Raw rows read | 525 |
| Exact duplicate rows removed | 25 |
| Rows quarantined | 17 (10 invalid dates, 8 missing unit_price; 1 row had both) |
| Rows accepted into clean CSV | **483** |
| Reconciliation | 483 + 25 + 17 = 525 ✅ |
| Category labels fixed | 8 (e.g. `home ` → `Home`) |
| Revenue (quantity × unit_price, valid & not returned) | **699,180** |
| Gross profit (valid & not returned) | 244,662.88 |
| Validation tests | 3 of 3 PASS |

## Repository structure

```
data/raw/retail-sales-raw.csv        ← ORIGINAL input (never modified)
data/raw/data-dictionary.xlsx        ← supplied field definitions
data/raw/validation-template.csv     ← supplied test template
src/clean_transactions.py            ← cleaning script (the workflow)
src/make_summary_image.py            ← builds the summary picture
tests/run_validation.py              ← runs the 3 validation tests
tests/synthetic/                     ← synthetic test inputs (created by the test script)
output/retail-sales-clean.csv        ← CLEAN CSV (main deliverable)
output/quality-log.csv / .md         ← QUALITY LOG (main deliverable)
output/quarantine-rows.csv           ← rows set aside, with the reason
output/duplicate-rows-removed.csv    ← duplicate rows removed
output/validation-results.csv        ← filled validation template
output/evidence/                     ← evidence for each test + summary.png
```

## Tools and setup

- Python 3.10+ with **pandas** (and matplotlib for the summary picture only)
- Install: `pip install -r requirements.txt`

## How to reproduce

```bash
python src/clean_transactions.py      # creates the clean CSV + quality log in output/
python tests/run_validation.py        # runs T01–T03, writes output/validation-results.csv
python src/make_summary_image.py      # creates output/evidence/summary.png
```

## Original-to-output workflow (the steps)

1. **Read raw data as text.** Every column is read as text, so nothing is silently converted. The raw file is never overwritten (test T01 checks this).
2. **Remove exact duplicates.** A row is a duplicate only if **all 8 fields** match an earlier row. The first copy is kept. 25 rows were removed (ORD-0001 to ORD-0025 each appeared twice).
3. **Check duplicate order IDs.** After step 2, no `order_id` appears twice with different values (0 conflicts). Distinct transactions are never deleted just because their amounts match.
4. **Standardise labels.** `order_id`, `region` and `category` are trimmed, and `category` is put in title case. 8 labels were fixed: `home `, `office `, `electronics `, `accessories ` → `Home`, `Office`, `Electronics`, `Accessories`.
5. **Parse dates strictly.** Only `YYYY-MM-DD` is accepted (data dictionary: ISO date). 10 rows had the value `invalid-date` and were quarantined.
6. **Check prices.** Rows with a missing or non-numeric `unit_price` are quarantined (8 rows).
7. **Apply other documented constraints** (none failed in the supplied file, but they are enforced and tested in T03): quantity is a whole number ≥ 1, unit_price > 0, unit_cost ≥ 0, returned ∈ {0, 1}, region ∈ {North, South, East, West}, category ∈ {Office, Electronics, Home, Accessories}, order_id not blank.
8. **Calculate.** `revenue = quantity × unit_price` for valid, non-returned rows, plus `cost = quantity × unit_cost` and `gross_profit = revenue − cost`. For returned rows (`returned = 1`) all three are 0.
9. **Reconcile.** The script stops with an error if accepted + duplicates + quarantined ≠ raw rows.

## Assumptions and decisions

| # | Decision | Why |
|---|---|---|
| A1 | Only *exact* duplicates are removed, and the first copy is kept | Required by the learning guide. Rows with the same amounts but different IDs are separate sales. |
| A2 | Invalid-date and missing-price rows are **quarantined, not fixed or guessed** | Inventing a date or price would create fake data. The rows are saved in `quarantine-rows.csv` so they can be fixed at the source. |
| A3 | Duplicates are removed **before** quarantine rules | Each bad record is then counted once (e.g. ORD-0001 is 1 duplicate + 1 quarantined row, not 2 quarantined rows). |
| A4 | A row failing several rules is quarantined once, with all reasons listed | ORD-0086 shows `invalid_date;missing_unit_price`. The reconciliation stays exact. |
| A5 | Returned orders stay in the clean CSV with revenue/cost/profit = 0 | This keeps a full record of transactions while counting only kept sales as revenue, as the guide asks. |
| A6 | Category is title-cased as well as trimmed | `home` and `Home` are the same category. Without this fix, group totals would split. |
| A7 | Allowed region/category values come from the values seen in the data dictionary and data | The dictionary gives examples but no full list. This is documented as a limitation. |
| A8 | Currency is not stated, so amounts are reported as plain numbers | The source does not give a currency. |

## Validation (summary, full details in `output/validation-results.csv`)

| Test | Case | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Normal input: supplied raw file | 525 = accepted + duplicates + quarantined; unique IDs; valid dates & prices only; raw file unchanged | 483 + 25 + 17 = 525; all checks true; revenue 699,180 matches independent recalculation | PASS |
| T02 | Missing or empty input | Header-only → 0 rows, no crash; 0-byte file → clear error; missing file → clear error | As expected; no output written for failed runs | PASS |
| T03 | Constraint violation (8 synthetic rows) | 1 duplicate removed; 5 rows quarantined with the right reason; messy label fixed; returned row revenue 0 | As expected | PASS |

Synthetic test files are in `tests/synthetic/` and are clearly named `synthetic-*`.

## Limitations

- Quarantined rows (17) are **left out of revenue**. True revenue may be higher once the source fixes them. Of these, 8 rows have a valid quantity but no price, so their value is unknown.
- The data dictionary gives no full list of allowed regions/categories, no date range and no currency. The rules follow the values observed in the data.
- `unit_cost` is not checked against `unit_price` (for example, cost higher than price). That kind of check belongs in the later profitability analysis.
- Only exact duplicates are detected. Two separate orders with identical values would need a business rule, which was not provided.
