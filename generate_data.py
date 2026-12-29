"""Makes the sample order data (3 years). All made up, fixed seed.

Patterns built into the data (so the analysis has something to find):
  - Sales grow every year, with a strong November and December
  - The West region is the biggest. The South gets bigger discounts, so its margin is lower
  - Controllers are often sold at 35 to 40 percent discount, and lose money at that level
  - A small group of customers makes most of the sales (the classic 80/20 pattern)

Run:  python generate_data.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(2025)
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

# category: (price low, price high, cost as share of list price)
CATS = {"Sensors": (40, 400, 0.60), "Controllers": (200, 1500, 0.68), "Cables": (5, 80, 0.52),
        "Tools": (20, 300, 0.64), "Safety Gear": (15, 150, 0.58)}
products = []
for cat, (lo, hi, cr) in CATS.items():
    for k in range(1, 11):
        products.append({"product": f"{cat} {k:02d}", "category": cat,
                         "list_price": round(random.uniform(lo, hi), 2), "cost_ratio": cr})

REGIONS = ["West", "East", "North", "South"]
REGION_W = [0.35, 0.23, 0.22, 0.20]
SEGMENTS = ["Contractor", "OEM", "Distributor", "End User"]

# 400 customers; weight falls with rank so the top few buy a lot
customers = []
for i in range(1, 401):
    customers.append({"customer_id": f"C{i:04d}", "segment": random.choice(SEGMENTS),
                      "region": random.choices(REGIONS, REGION_W)[0], "weight": 1 / (i ** 0.85)})
random.shuffle(customers)
cust_w = [c["weight"] for c in customers]

MONTH_SEASON = {1: 0.80, 2: 0.85, 3: 0.95, 4: 1.0, 5: 1.05, 6: 1.0, 7: 0.9, 8: 0.9, 9: 1.0, 10: 1.1, 11: 1.35, 12: 1.45}
YEAR_GROWTH = {2023: 1.0, 2024: 1.10, 2025: 1.23}

rows = []
n = 1
d = date(2023, 1, 1)
while d <= date(2025, 12, 31):
    lines_today = int(random.gauss(11 * MONTH_SEASON[d.month] * YEAR_GROWTH[d.year], 3))
    if d.isoweekday() >= 6:
        lines_today //= 4
    for _ in range(max(lines_today, 0)):
        c = random.choices(customers, cust_w)[0]
        p = random.choice(products)
        qty = random.randint(3, 30) if p["category"] in ("Cables", "Safety Gear") else random.randint(1, 8)
        if p["category"] == "Controllers" and random.random() < 0.15:
            disc = random.choice([0.35, 0.40])
        else:
            base = [0, 0, 0.05, 0.10, 0.15, 0.20]
            disc = random.choice(base)
            if c["region"] == "South":
                disc = min(0.25, disc + random.choice([0, 0.05, 0.10]))
            if random.random() < 0.02:
                disc = 0.30
        sales = round(qty * p["list_price"] * (1 - disc), 2)
        cost = round(qty * p["list_price"] * p["cost_ratio"] * random.uniform(0.97, 1.03), 2)
        rows.append([f"S{n:06d}", d.isoformat(), c["customer_id"], c["segment"], c["region"], p["category"],
                     p["product"], qty, p["list_price"], disc, sales, cost, round(sales - cost, 2)])
        n += 1
    d += timedelta(days=1)

with open(OUT / "orders.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["order_id", "order_date", "customer_id", "segment", "region", "category", "product", "quantity",
                "list_price", "discount", "sales", "cost", "profit"])
    w.writerows(rows)
print(len(rows), "rows written to", OUT / "orders.csv")
