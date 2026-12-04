"""Creates output/evidence/summary.png - a readable picture of the reconciliation and
validation results (for the README and LinkedIn post). Run after the two other scripts."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
log = pd.read_csv(ROOT / "output/quality-log.csv")
val = pd.read_csv(ROOT / "output/validation-results.csv")
v = dict(zip(log["check"], log["value"]))

fig = plt.figure(figsize=(11, 5.6), dpi=150)
fig.suptitle("Task 01 - Clean transaction records (synthetic practice data)",
             fontsize=15, fontweight="bold", x=0.04, ha="left")

ax = fig.add_axes([0.17, 0.46, 0.45, 0.36])
labels = ["Accepted", "Duplicates removed", "Quarantined"]
nums = [int(v["rows_accepted"]), int(v["exact_duplicates_removed"]), int(v["rows_quarantined_total"])]
bars = ax.barh(labels[::-1], nums[::-1], color=["#c0504d", "#e3a33b", "#2f6db5"])
for b, n in zip(bars, nums[::-1]):
    ax.text(b.get_width() + 5, b.get_y() + b.get_height() / 2, str(n), va="center", fontsize=11)
ax.set_xlim(0, 560)
ax.set_title(
    f"Row reconciliation: {nums[0]} + {nums[1]} + {nums[2]} = {sum(nums)} "
             f"(raw {v['raw_rows_read']})  [{v['reconciliation_check']}]", fontsize=11, loc="left")
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)

fig.text(0.66, 0.80, "Key facts", fontsize=12, fontweight="bold")
facts = [f"Invalid dates quarantined: {v['quarantine_invalid_date']}",
         f"Missing unit_price quarantined: {v['quarantine_missing_unit_price']}",
         "(1 row had both problems)",
         f"Category labels fixed: {v['category_labels_standardised']}",
         f"Returned rows (revenue = 0): {v['accepted_returned_rows']}",
         f"Revenue (valid, not returned): {float(v['total_revenue_non_returned']):,.0f}",
         f"Gross profit: {float(v['total_gross_profit_non_returned']):,.2f}"]
for i, t in enumerate(facts):
    fig.text(0.66, 0.74 - i * 0.045, t, fontsize=10.5)

tax = fig.add_axes([0.06, 0.04, 0.88, 0.30]); tax.axis("off")
tax.set_title(
    "Validation tests", fontsize=12, fontweight="bold", loc="left")
cells = [[r.test_id, r.test_case.split(" (")[0], r.pass_fail] for r in val.itertuples()]
t = tax.table(cellText=cells, colLabels=["Test", "Case", "Result"], loc="upper left",
              colWidths=[0.08, 0.77, 0.15], cellLoc="left")
t.auto_set_font_size(False); t.set_fontsize(10.5); t.scale(1, 1.7)
for cell in t.get_celld().values():
    cell.PAD = 0.02
for (r, c), cell in t.get_celld().items():
    if r == 0:
        cell.set_text_props(fontweight="bold")
    elif c == 2:
        cell.set_text_props(color="#1a7f37" if cell.get_text().get_text() == "PASS" else "#c00",
                            fontweight="bold")
out = ROOT / "output/evidence/summary.png"
fig.savefig(out)
print("saved", out)
