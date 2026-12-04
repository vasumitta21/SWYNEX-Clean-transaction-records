"""
Validation tests for clean_transactions.py.
Fills output/validation-results.csv using the columns of validation-template.csv
and saves the evidence of each test in output/evidence/.

All extra test inputs are SYNTHETIC and are created by this script in tests/synthetic/.

Usage:  python tests/run_validation.py
"""

import sys
import traceback
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from clean_transactions import run  # noqa: E402

SYN = ROOT / "tests" / "synthetic"
EVID = ROOT / "output" / "evidence"
SYN.mkdir(parents=True, exist_ok=True)
EVID.mkdir(parents=True, exist_ok=True)
HEADER = "order_id,date,region,category,quantity,unit_price,unit_cost,returned\n"
results = []


def record(test_id, case, expected, observed, passed, evidence):
    results.append({"test_id": test_id, "test_case": case, "expected": expected,
                    "observed": observed, "pass_fail": "PASS" if passed else "FAIL",
                    "evidence": evidence})


# ---------------- T01: normal input (the supplied raw file) ----------------
raw_path = ROOT / "data/raw/retail-sales-raw.csv"
raw_before = raw_path.read_bytes()
clean_df, quar, dups, log = run(raw_path, EVID / "T01")
raw_unchanged = raw_path.read_bytes() == raw_before
vals = dict(zip(log["check"], log["value"]))
expected_rev = float((clean_df.loc[clean_df.returned == 0, "quantity"]
                      * clean_df.loc[clean_df.returned == 0, "unit_price"]).sum())
obs = (f"raw={vals['raw_rows_read']}, accepted={len(clean_df)}, duplicates={len(dups)}, "
       f"quarantined={len(quar)}, reconciliation={vals['reconciliation_check']}, "
       f"no dup order_id in clean={clean_df.order_id.is_unique}, "
       f"no invalid dates/prices in clean={clean_df.date.notna().all() and clean_df.unit_price.notna().all()}, "
       f"categories={sorted(clean_df.category.unique())}, revenue={vals['total_revenue_non_returned']}, "
       f"raw file unchanged={raw_unchanged}")
passed = (vals["reconciliation_check"] == "PASS" and clean_df.order_id.is_unique
          and raw_unchanged and len(clean_df) + len(dups) + len(quar) == 525
          and set(clean_df.category) == {"Accessories", "Electronics", "Home", "Office"}
          and abs(expected_rev - vals["total_revenue_non_returned"]) < 0.01)
record("T01", "Normal input: retail-sales-raw.csv (525 rows)",
       "accepted + duplicates + quarantined = 525; clean CSV has unique order_ids, only valid "
       "ISO dates, no missing unit_price, 4 trimmed category labels; raw file unchanged",
       obs, passed, "output/evidence/T01/quality-log.md; output/evidence/T01/quarantine-rows.csv")

# ---------------- T02: missing or empty input ----------------
obs_parts, ok = [], True
# (a) header only
(SYN / "synthetic-header-only.csv").write_text(HEADER)
c, q, d, _ = run(SYN / "synthetic-header-only.csv", EVID / "T02_header_only")
obs_parts.append(f"header-only -> accepted={len(c)}, quarantined={len(q)}, duplicates={len(d)}, no crash")
ok &= len(c) == 0 and len(q) == 0 and len(d) == 0
# (b) 0-byte file and (c) missing file must fail with a clear message
(SYN / "synthetic-empty-0-bytes.csv").write_text("")
for label, p, exc in [("0-byte file", SYN / "synthetic-empty-0-bytes.csv", ValueError),
                      ("missing file", SYN / "does-not-exist.csv", FileNotFoundError)]:
    try:
        run(p, EVID / "T02_should_not_exist")
        obs_parts.append(f"{label} -> NO ERROR (unexpected)")
        ok = False
    except exc as e:
        obs_parts.append(f"{label} -> {type(e).__name__}: {e.args[0].split(':')[0]}")
(EVID / "T02-observed.txt").write_text("\n".join(obs_parts) + "\n")
record("T02", "Missing or empty input (header-only, 0-byte file, file not found)",
       "Header-only: 0 rows out, no crash. 0-byte: clear ValueError. Missing: clear FileNotFoundError. "
       "No output written for failed runs",
       "; ".join(obs_parts), ok and not (EVID / "T02_should_not_exist").exists(),
       "output/evidence/T02-observed.txt; tests/synthetic/synthetic-header-only.csv")

# ---------------- T03: constraint violations ----------------
rows = [
    "SYN-0001,2026-02-01,North,Office,2,100,60,0",      # valid -> accepted
    "SYN-0001,2026-02-01,North,Office,2,100,60,0",      # exact duplicate -> removed
    "SYN-0002,2026-13-45,South,Home,1,100,60,0",        # impossible date -> invalid_date
    "SYN-0003,01/02/2026,East,Home,1,100,60,0",         # wrong format -> invalid_date
    "SYN-0004,2026-02-03,West,Electronics,3,,60,0",     # missing price
    "SYN-0005,2026-02-04,West,Electronics,-2,100,60,0", # negative quantity
    "SYN-0006,2026-02-05,Central,Home,1,100,60,0",      # unknown region
    "SYN-0007,2026-02-06,East, accessories ,1,100,60,1",# messy label + returned -> accepted, revenue 0
]
(SYN / "synthetic-constraint-violations.csv").write_text(HEADER + "\n".join(rows) + "\n")
c, q, d, _ = run(SYN / "synthetic-constraint-violations.csv", EVID / "T03")
reasons = dict(zip(q.order_id, q.reason))
expected_reasons = {"SYN-0002": "invalid_date", "SYN-0003": "invalid_date",
                    "SYN-0004": "missing_unit_price", "SYN-0005": "invalid_quantity",
                    "SYN-0006": "unknown_region"}
syn7 = c[c.order_id == "SYN-0007"]
ok = (reasons == expected_reasons and list(d.order_id) == ["SYN-0001"]
      and sorted(c.order_id) == ["SYN-0001", "SYN-0007"]
      and syn7.category.iloc[0] == "Accessories" and syn7.revenue.iloc[0] == 0
      and c.loc[c.order_id == "SYN-0001", "revenue"].iloc[0] == 200)
record("T03", "Constraint violation (8 synthetic rows breaking documented rules)",
       f"accepted=[SYN-0001, SYN-0007]; duplicate=[SYN-0001]; quarantined={expected_reasons}; "
       "SYN-0007 category -> 'Accessories', revenue 0 (returned); SYN-0001 revenue 200",
       f"accepted={sorted(c.order_id)}; duplicate={list(d.order_id)}; quarantined={reasons}; "
       f"SYN-0007 category='{syn7.category.iloc[0]}', revenue={syn7.revenue.iloc[0]}",
       ok, "output/evidence/T03/quarantine-rows.csv; tests/synthetic/synthetic-constraint-violations.csv")

out = pd.DataFrame(results)
out.to_csv(ROOT / "output" / "validation-results.csv", index=False)
for r in results:
    print(f"{r['test_id']}  {r['pass_fail']}  {r['test_case']}\n    observed: {r['observed']}\n")
