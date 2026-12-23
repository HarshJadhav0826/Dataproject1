"""Clean the raw data, load it into SQLite, draw charts and write insights."""
from pathlib import Path
import sqlite3
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "outputs" / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(ROOT / "data" / "raw_sales.csv")
raw_rows = len(df)
df = df.drop_duplicates(subset="order_id").copy()
dups = raw_rows - len(df)
df["region"] = df["region"].str.strip().str.title()
df["city"] = df["city"].str.strip()
missing = int(df["discount"].isna().sum())
df["discount"] = df["discount"].fillna(0)  # assumption: blank means no discount
df["sales"] = (df.quantity * df.unit_price * (1 - df.discount)).round(2)
df["cost"] = (df.quantity * df.unit_cost).round(2)
df["profit"] = (df.sales - df.cost).round(2)
df.to_csv(ROOT / "data" / "clean_sales.csv", index=False)

with sqlite3.connect(ROOT / "data" / "retail.db") as con:
    con.execute("DROP TABLE IF EXISTS sales")
    con.executescript((ROOT / "sql" / "schema.sql").read_text())
    df.to_sql("sales", con, if_exists="append", index=False)

d = df.assign(date=pd.to_datetime(df.order_date))
d["year"], d["month"] = d.date.dt.year, d.date.dt.to_period("M").astype(str)
monthly = d.groupby("month").sales.sum() / 1e5
cat = d.groupby("category")[["sales","profit"]].sum().sort_values("sales")
region = d.groupby("region")[["sales","profit"]].sum().sort_values("sales")
disc = d.groupby("discount")[["sales","profit"]].sum()
disc["margin"] = disc.profit / disc.sales * 100

def save(ax, title, ylabel, name):
    ax.set_title(title); ax.set_ylabel(ylabel); ax.set_xlabel("")
    plt.tight_layout(); plt.savefig(CHARTS / name, dpi=130); plt.close()

plt.figure(figsize=(11,4)); ax = monthly.plot(marker="o"); save(ax, "Monthly sales", "INR lakh", "monthly_sales.png")
plt.figure(figsize=(7,4)); ax = (cat.sales/1e5).plot.bar(rot=0); save(ax, "Sales by category", "INR lakh", "category_sales.png")
plt.figure(figsize=(7,4)); ax = (region.sales/1e5).plot.bar(rot=0); save(ax, "Sales by region", "INR lakh", "region_sales.png")
plt.figure(figsize=(7,4)); ax = disc.margin.plot.bar(rot=0); ax.axhline(0, color="black", lw=.8); save(ax, "Profit margin by discount", "Margin %", "discount_margin.png")

y = d.groupby("year").sales.sum()
top = cat.sales.idxmax()
loss = d[d.profit < 0]
text = f"""# Key insights (synthetic data)

- Cleaning: {raw_rows} raw rows, {dups} duplicates removed, {missing} blank discounts set to 0, {len(df)} final orders.
- Total sales: INR {df.sales.sum()/1e7:.2f} crore; profit: INR {df.profit.sum()/1e7:.2f} crore; margin {df.profit.sum()/df.sales.sum():.1%}.
- Sales growth 2025 vs 2024: {y[2025]/y[2024]-1:.1%}.
- Top category: {top}, {cat.sales.max()/df.sales.sum():.1%} of sales.
- Top region: {region.sales.idxmax()}; lowest region: {region.sales.idxmin()}.
- Loss-making orders: {len(loss)} ({len(loss)/len(df):.1%}), total loss INR {-loss.profit.sum()/1e5:.1f} lakh.
- Margin by discount: {", ".join(f"{k:.0%} discount = {v:.1f}%" for k, v in disc.margin.items()) }.

## Recommendations
1. Review 20% and 30% discounts, especially on low-margin Electronics.
2. Plan stock and staffing ahead of the October-November peak.
3. Investigate why the lowest region trails before spending on expansion.
"""
(ROOT / "outputs" / "insights.md").write_text(text)
print(text)
