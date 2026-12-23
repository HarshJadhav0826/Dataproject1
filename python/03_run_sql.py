"""Run every named query in sql/analysis_queries.sql and save each result as CSV."""
from pathlib import Path
import sqlite3, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "outputs" / "sql_results"; out.mkdir(parents=True, exist_ok=True)
blocks = (ROOT / "sql" / "analysis_queries.sql").read_text().split("-- name: ")[1:]
with sqlite3.connect(ROOT / "data" / "retail.db") as con:
    for block in blocks:
        name, query = block.split("\n", 1)
        res = pd.read_sql(query, con)
        res.to_csv(out / f"{name.strip()}.csv", index=False)
        print(f"\n== {name} ==\n{res.head(8).to_string(index=False)}")
