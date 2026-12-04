"""One timed run of the question on data/orders.csv (the Tools #1 file), in a fresh process.

Question: revenue and order count per city, top 10 by revenue.
usage: .venv/bin/python race.py pandas|polars|polars_lazy|duckdb
Prints one JSON line: engine, seconds (read + group; import timed apart), CPU cores used, peak RSS (MiB), top 3.
"""
import json, resource, sys, time
from pathlib import Path

CSV = str(Path(__file__).parent / "data/orders.csv")
engine = sys.argv[1]
ti = time.perf_counter()
if engine == "pandas":
    import pandas as pd
elif engine == "duckdb":
    import duckdb
else:
    import polars as pl
r0 = resource.getrusage(resource.RUSAGE_SELF)
t0 = time.perf_counter()
if engine == "pandas":
    df = pd.read_csv(CSV)
    top = (df.groupby("city")["amount"].agg(revenue="sum", orders="count")
             .sort_values("revenue", ascending=False).head(10).reset_index())
    rows = [(r.city, round(r.revenue, 2), int(r.orders)) for r in top.itertuples()]
elif engine == "polars":
    df = pl.read_csv(CSV)
    top = (df.group_by("city").agg(revenue=pl.col("amount").sum(), orders=pl.len())
             .sort("revenue", descending=True).head(10))
    rows = [(c, round(r, 2), int(o)) for c, r, o in top.iter_rows()]
elif engine == "polars_lazy":
    top = (pl.scan_csv(CSV).group_by("city").agg(revenue=pl.col("amount").sum(), orders=pl.len())
             .sort("revenue", descending=True).head(10).collect())
    rows = [(c, round(r, 2), int(o)) for c, r, o in top.iter_rows()]
elif engine == "duckdb":
    rows = duckdb.sql(f"""SELECT city, round(sum(amount), 2) AS revenue, count(*) AS orders
        FROM '{CSV}' GROUP BY city ORDER BY revenue DESC LIMIT 10""").fetchall()
else:
    sys.exit(f"unknown engine {engine}")
secs = time.perf_counter() - t0
r1 = resource.getrusage(resource.RUSAGE_SELF)
cores = (r1.ru_utime - r0.ru_utime + r1.ru_stime - r0.ru_stime) / secs
print(json.dumps({"engine": engine, "import_s": round(t0 - ti, 2), "seconds": round(secs, 2),
                  "avg_cores": round(cores, 1), "peak_rss_mib": round(r1.ru_maxrss / 1024),
                  "load": open("/proc/loadavg").read().split()[0],
                  "mhz": round(sum(float(l.split(":")[1]) for l in open("/proc/cpuinfo") if l.startswith("cpu MHz")) / 16), "top3": [list(r) for r in rows[:3]]}))
