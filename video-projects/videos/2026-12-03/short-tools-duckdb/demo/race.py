"""One timed run of the race question on data/orders.csv, in a fresh process.

Question: revenue and order count per city, top 10 by revenue.
usage: .venv/bin/python race.py pandas|pandas_usecols|pandas_pyarrow|duckdb
Prints one JSON line: engine, seconds (read + group; the import is timed apart as import_s), peak RSS MB, the top 3 rows.
"""
import json, resource, sys, time
from pathlib import Path

CSV = str(Path(__file__).parent / "data/orders.csv")
engine = sys.argv[1]
ti = time.perf_counter()
if engine.startswith("pandas"):
    import pandas as pd
else:
    import duckdb
r0 = resource.getrusage(resource.RUSAGE_SELF)
t0 = time.perf_counter()
read_s = None
if engine.startswith("pandas"):
    kw = {"pandas_usecols": {"usecols": ["city", "amount"]}, "pandas_pyarrow": {"engine": "pyarrow"}}.get(engine, {})
    df = pd.read_csv(CSV, **kw)
    read_s = round(time.perf_counter() - t0, 2)
    top = (df.groupby("city")["amount"].agg(revenue="sum", orders="count")
             .sort_values("revenue", ascending=False).head(10).reset_index())
    rows = [(r.city, round(r.revenue, 2), int(r.orders)) for r in top.itertuples()]
elif engine == "duckdb":
    rows = duckdb.sql(f"""
        SELECT city, round(sum(amount), 2) AS revenue, count(*) AS orders
        FROM '{CSV}' GROUP BY city ORDER BY revenue DESC LIMIT 10""").fetchall()
else:
    sys.exit(f"unknown engine {engine}")
secs = time.perf_counter() - t0
r1 = resource.getrusage(resource.RUSAGE_SELF)
cores = (r1.ru_utime - r0.ru_utime + r1.ru_stime - r0.ru_stime) / secs
peak_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
print(json.dumps({"engine": engine, "import_s": round(t0 - ti, 2), "seconds": round(secs, 2), "read_s": read_s, "avg_cores": round(cores, 1), "peak_rss_mb": round(peak_mb),
                  "top3": [list(r) for r in rows[:3]]}))
