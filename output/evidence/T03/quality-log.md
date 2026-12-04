# Quality log

Input: `synthetic-constraint-violations.csv`

| Check | Value | Details |
|---|---|---|
| raw_rows_read | 8 | Rows in the input file (excluding header) |
| exact_duplicates_removed | 1 | Rows identical in all 8 fields to an earlier row; first copy kept. IDs: SYN-0001 |
| order_id_conflicts_after_dedup | 0 | Same order_id with different values (kept, flagged for review): none |
| category_labels_standardised | 1 | Trimmed spaces / fixed case, e.g. 'home ' -> 'Home' |
| quarantine_invalid_date | 2 | SYN-0002, SYN-0003 |
| quarantine_missing_unit_price | 1 | SYN-0004 |
| quarantine_non_positive_unit_price | 0 | none |
| quarantine_invalid_unit_cost | 0 | none |
| quarantine_invalid_quantity | 1 | SYN-0005 |
| quarantine_invalid_returned_flag | 0 | none |
| quarantine_unknown_region | 1 | SYN-0006 |
| quarantine_unknown_category | 0 | none |
| quarantine_missing_order_id | 0 | none |
| rows_quarantined_total | 5 | Unique rows failing at least one rule |
| rows_accepted | 2 | Rows written to the clean CSV |
| accepted_returned_rows | 1 | Kept in clean CSV but revenue set to 0 (returned = 1) |
| total_revenue_non_returned | 200.0 | SUM(quantity x unit_price) for valid, non-returned rows |
| total_gross_profit_non_returned | 80.0 | SUM(revenue - quantity x unit_cost) for valid, non-returned rows |
| reconciliation_check | PASS | accepted 2 + duplicates 1 + quarantined 5 = 8 vs raw 8 |
