"""Runs the SQL queries on the order data, saves the result tables, draws the charts and prints the key numbers.

Run:  python analysis.py
Needs: pandas, matplotlib
"""
import re
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
CH = ROOT / "charts"
RES = ROOT / "results"
CH.mkdir(exist_ok=True)
RES.mkdir(exist_ok=True)

BLUE, ORANGE, GREY, RED = "#1f3a5f", "#e8833a", "#9aa5b1", "#c62828"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": 0.25, "figure.dpi": 110})

# ---------- load and run the SQL ----------
orders = pd.read_csv(ROOT / "data" / "orders.csv")
con = sqlite3.connect(":memory:")
orders.to_sql("orders", con, index=False)

sql_text = (ROOT / "sql" / "queries.sql").read_text()
R = {}
for block in re.split(r"-- name: ", sql_text)[1:]:
    name, query = block.split("\n", 1)
    query = "\n".join(l for l in query.splitlines() if not l.strip().startswith("--"))
    R[name.strip()] = pd.read_sql(query, con)
    R[name.strip()].to_csv(RES / f"{name.strip()}.csv", index=False)

# ---------- check the SQL against pandas (never trust one calculation) ----------
assert abs(R["monthly"]["sales"].sum() - orders["sales"].sum()) < 0.5, "monthly total does not match"
assert abs(R["category"]["profit"].sum() - orders["profit"].sum()) < 0.5, "category total does not match"
assert abs(R["region"]["sales"].sum() - orders["sales"].sum()) < 0.5, "region total does not match"
assert R["discount_band"]["order_lines"].sum() == len(orders), "discount bands lost rows"
print("SQL totals match pandas totals: OK")

# ---------- charts ----------
# 1. Monthly sales with 3 month moving average
m = R["monthly"].copy()
m["ma3"] = m["sales"].rolling(3).mean()
fig, ax = plt.subplots(figsize=(10, 4))
ax.bar(m["year_month"], m["sales"] / 1000, color=GREY, label="Monthly sales")
ax.plot(m["year_month"], m["ma3"] / 1000, color=ORANGE, lw=2.5, label="3-month average")
ax.set_xticks(range(0, len(m), 3))
ax.set_xticklabels(m["year_month"][::3], rotation=45, ha="right")
ax.set_ylabel("Sales ($ thousands)")
ax.set_title("Monthly sales: growing, with a strong November and December", loc="left", fontweight="bold")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(CH / "01_monthly_sales.png"); plt.close(fig)

# 2. Category: sales and margin
c = R["category"].sort_values("sales")
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
axs[0].barh(c["category"], c["sales"] / 1e6, color=BLUE)
axs[0].set_title("Sales ($ millions)", loc="left", fontweight="bold")
cols = [RED if v < c["margin_pct"].mean() - 4 else BLUE for v in c["margin_pct"]]
axs[1].barh(c["category"], c["margin_pct"], color=cols)
axs[1].set_title("Profit margin (%)", loc="left", fontweight="bold")
for i, v in enumerate(c["margin_pct"]):
    axs[1].text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=9)
fig.tight_layout(); fig.savefig(CH / "02_category.png"); plt.close(fig)

# 3. Region: sales and margin
r = R["region"]
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.bar(r["region"], r["sales"] / 1e6, color=BLUE)
ax.set_ylabel("Sales ($ millions)")
ax2 = ax.twinx()
ax2.plot(r["region"], r["margin_pct"], color=ORANGE, marker="o", lw=2.5)
ax2.set_ylabel("Margin (%)", color=ORANGE)
ax2.grid(False)
ax2.set_ylim(20, 32)
ax2.spines["right"].set_visible(True)
for x, v in zip(r["region"], r["margin_pct"]):
    ax2.text(x, v + 0.5, f"{v:.1f}%", ha="center", color=ORANGE, fontsize=9)
ax.set_title("Region: sales (bars) and margin (line)", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig(CH / "03_region.png"); plt.close(fig)

# 4. Discount band vs margin
d = R["discount_band"]
fig, ax = plt.subplots(figsize=(8, 3.8))
colors = [RED if v < 0 else BLUE for v in d["margin_pct"]]
ax.bar(d["discount_band"].str[3:], d["margin_pct"], color=colors)
for i, v in enumerate(d["margin_pct"]):
    ax.text(i, v + (0.6 if v >= 0 else -2.2), f"{v:.1f}%", ha="center", fontsize=9)
ax.axhline(0, color="black", lw=0.8)
ax.set_ylim(-14, 43)
ax.set_ylabel("Margin (%)")
ax.set_title("Bigger discounts, lower margin", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig(CH / "04_discount_margin.png"); plt.close(fig)

# 5. Pareto: share of sales by share of customers
p = R["pareto"].copy()
p["cust_pct"] = 100 * p["rnk"] / len(p)
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(p["cust_pct"], p["cumulative_pct"], color=BLUE, lw=2.5)
ax.axhline(80, color=GREY, ls="--")
n80 = int(p.loc[p["cumulative_pct"] >= 80, "rnk"].iloc[0])
ax.axvline(100 * n80 / len(p), color=ORANGE, ls="--")
ax.annotate(f"{n80} customers ({100 * n80 / len(p):.0f}%)\nmake 80% of sales", (100 * n80 / len(p), 80),
            xytext=(35, 50), arrowprops=dict(arrowstyle="->"))
ax.set_xlabel("Share of customers (%), biggest first")
ax.set_ylabel("Share of sales (%)")
ax.set_title("A small group of customers makes most of the sales", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig(CH / "05_pareto.png"); plt.close(fig)

# ---------- key numbers ----------
cd = R["category_discount"]
ctrl_hi = cd[(cd.category == "Controllers") & (cd.discount_band == "over 30%")].iloc[0]
ctrl_lo = cd[(cd.category == "Controllers") & (cd.discount_band == "30% or less")].iloc[0]
others_hi = cd[(cd.category != "Controllers") & (cd.discount_band == "over 30%")]
y = R["yearly"]
facts = {
    "total_sales": orders["sales"].sum(), "total_profit": orders["profit"].sum(),
    "margin": 100 * orders["profit"].sum() / orders["sales"].sum(),
    "lines": len(orders), "customers": orders["customer_id"].nunique(),
    "n80": n80, "n80_pct": 100 * n80 / len(p),
    "growth_2024": y.loc[y.year == 2024, "growth_pct"].iloc[0], "growth_2025": y.loc[y.year == 2025, "growth_pct"].iloc[0],
    "ctrl_hi_lines": ctrl_hi.order_lines, "ctrl_hi_profit": ctrl_hi.profit, "ctrl_hi_margin": ctrl_hi.margin_pct,
    "ctrl_lo_margin": ctrl_lo.margin_pct, "loss_lines": int(R["loss_lines"]["lines_with_loss"].sum()),
    "loss_total": R["loss_lines"]["total_loss"].sum(),
    "top10_share": 100 * p["sales"].head(10).sum() / p["sales"].sum(),
    "top20pct_share": 100 * p["sales"].head(int(len(p) * 0.2)).sum() / p["sales"].sum(),
}
orders["month"] = orders["order_date"].str[5:7]
nd_share = orders[orders.month.isin(["11", "12"])]["sales"].sum() / orders["sales"].sum() * 100
facts["novdec_share"] = nd_share
print("\nKEY NUMBERS")
for k, v in facts.items():
    print(f"{k:16s} {v:,.2f}" if isinstance(v, float) else f"{k:16s} {v}")
print("\nCATEGORY\n", R["category"].to_string(index=False))
print("\nREGION\n", R["region"].to_string(index=False))
print("\nDISCOUNT BAND\n", R["discount_band"].to_string(index=False))
print("\nCATEGORY x DISCOUNT\n", R["category_discount"].to_string(index=False))
print("\nYEARLY\n", R["yearly"].to_string(index=False))
print("\nLOSS LINES\n", R["loss_lines"].to_string(index=False))
print("\nBEST MONTHS\n", R["best_months"].to_string(index=False))
