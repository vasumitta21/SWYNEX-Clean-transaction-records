# Quality log

Input: `retail-sales-raw.csv`

| Check | Value | Details |
|---|---|---|
| raw_rows_read | 525 | Rows in the input file (excluding header) |
| exact_duplicates_removed | 25 | Rows identical in all 8 fields to an earlier row; first copy kept. IDs: ORD-0001, ORD-0002, ORD-0003, ORD-0004, ORD-0005, ORD-0006, ORD-0007, ORD-0008, ORD-0009, ORD-0010, ORD-0011, ORD-0012, ORD-0013, ORD-0014, ORD-0015, ORD-0016, ORD-0017, ORD-0018, ORD-0019, ORD-0020, ORD-0021, ORD-0022, ORD-0023, ORD-0024, ORD-0025 |
| order_id_conflicts_after_dedup | 0 | Same order_id with different values (kept, flagged for review): none |
| category_labels_standardised | 8 | Trimmed spaces / fixed case, e.g. 'home ' -> 'Home' |
| quarantine_invalid_date | 10 | ORD-0001, ORD-0018, ORD-0035, ORD-0052, ORD-0069, ORD-0086, ORD-0103, ORD-0120, ORD-0137, ORD-0154 |
| quarantine_missing_unit_price | 8 | ORD-0002, ORD-0023, ORD-0044, ORD-0065, ORD-0086, ORD-0107, ORD-0128, ORD-0149 |
| quarantine_non_positive_unit_price | 0 | none |
| quarantine_invalid_unit_cost | 0 | none |
| quarantine_invalid_quantity | 0 | none |
| quarantine_invalid_returned_flag | 0 | none |
| quarantine_unknown_region | 0 | none |
| quarantine_unknown_category | 0 | none |
| quarantine_missing_order_id | 0 | none |
| rows_quarantined_total | 17 | Unique rows failing at least one rule |
| rows_accepted | 483 | Rows written to the clean CSV |
| accepted_returned_rows | 39 | Kept in clean CSV but revenue set to 0 (returned = 1) |
| total_revenue_non_returned | 699180.0 | SUM(quantity x unit_price) for valid, non-returned rows |
| total_gross_profit_non_returned | 244662.88 | SUM(revenue - quantity x unit_cost) for valid, non-returned rows |
| reconciliation_check | PASS | accepted 483 + duplicates 25 + quarantined 17 = 525 vs raw 525 |
