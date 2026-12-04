"""Write data/orders.csv: ~15M fake orders (~1 GB), seed fixed, for the pandas vs DuckDB race.

The generator uses DuckDB only because it writes a 1 GB CSV in seconds; the race reads the plain CSV.
usage: .venv/bin/python make_data.py [rows]
"""
import sys, time
from pathlib import Path
import duckdb

rows = int(sys.argv[1]) if len(sys.argv) > 1 else 15_000_000
out = Path(__file__).parent / "data/orders.csv"; out.parent.mkdir(exist_ok=True)
cities = ["Mumbai","Delhi","Bengaluru","Hyderabad","Chennai","Kolkata","Pune","Ahmedabad","Jaipur","Lucknow",
          "Surat","Kochi","Indore","Bhopal","Nagpur","Visakhapatnam","Vijayawada","Coimbatore","Patna","Chandigarh"]
cats = ["groceries","electronics","fashion","books","home","beauty","toys","sports","pharmacy","food"]
pay = ["UPI","card","cash","wallet"]
t = time.time()
con = duckdb.connect()
con.execute("SELECT setseed(0.42)")
con.execute(f"""
COPY (
  SELECT i AS order_id,
         TIMESTAMP '2025-01-01' + to_seconds(CAST(floor(random()*31536000) AS BIGINT)) AS order_ts,
         ({cities!r})[1 + CAST(floor(random()*{len(cities)}) AS INT)] AS city,
         ({cats!r})[1 + CAST(floor(random()*{len(cats)}) AS INT)] AS category,
         ({pay!r})[1 + CAST(floor(random()*{len(pay)}) AS INT)] AS payment,
         1 + CAST(floor(random()*5) AS INT) AS qty,
         round(20 + random()*4980, 2) AS amount
  FROM range({rows}) t(i)
) TO '{out}' (HEADER, DELIMITER ',')
""")
print(f"{rows:,} rows, {out.stat().st_size/1e9:.2f} GB, {time.time()-t:.1f} s -> {out}")
