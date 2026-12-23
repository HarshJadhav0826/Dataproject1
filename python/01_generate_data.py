"""Create a synthetic (made-up) retail sales dataset with deliberate quality problems."""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)
N = 5000
products = {  # name: (category, unit price INR, cost ratio)
    "Laptop": ("Electronics", 52000, .82), "Smartphone": ("Electronics", 18000, .80),
    "Headphones": ("Electronics", 2500, .60), "Office Chair": ("Furniture", 7500, .70),
    "Desk": ("Furniture", 11000, .74), "Bookshelf": ("Furniture", 4800, .68),
    "Notebook Pack": ("Stationery", 350, .55), "Pen Set": ("Stationery", 250, .50),
    "T-Shirt": ("Clothing", 700, .52), "Jeans": ("Clothing", 1800, .58),
}
regions = {"West": ["Mumbai", "Pune"], "North": ["Delhi", "Jaipur"],
           "South": ["Bengaluru", "Chennai"], "East": ["Kolkata", "Patna"]}
dates = pd.date_range("2024-01-01", "2025-12-31")
w = np.where(dates.month.isin([10, 11]), 1.7, 1.0) * np.where(dates.year == 2025, 1.15, 1.0)
rows = []
for i, d in enumerate(np.sort(rng.choice(dates, N, p=w / w.sum()))):
    p = rng.choice(list(products), p=[.05,.10,.14,.07,.05,.06,.16,.13,.14,.10])
    cat, price, cost = products[p]
    region = rng.choice(list(regions), p=[.34,.27,.26,.13])
    disc = rng.choice([0, .05, .10, .20, .30], p=[.40,.22,.20,.12,.06])
    rows.append([f"ORD{i+1:05d}", pd.Timestamp(d).date().isoformat(),
                 f"C{rng.integers(1, 901):04d}", region, rng.choice(regions[region]),
                 cat, p, int(rng.integers(1, 6)), price, float(disc), round(price * cost, 2)])
df = pd.DataFrame(rows, columns=["order_id","order_date","customer_id","region","city",
     "category","product","quantity","unit_price","discount","unit_cost"])
# deliberate problems for the cleaning step
df.loc[rng.choice(N, 150, False), "region"] = df["region"].str.upper()
df.loc[rng.choice(N, 100, False), "city"] = "  " + df["city"] + " "
df.loc[rng.choice(N, 80, False), "discount"] = np.nan
df = pd.concat([df, df.sample(60, random_state=1)], ignore_index=True)
df.to_csv(ROOT / "data" / "raw_sales.csv", index=False)
print("raw rows:", len(df))
