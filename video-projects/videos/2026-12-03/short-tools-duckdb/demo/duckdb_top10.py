import time, resource
import duckdb

t = time.perf_counter()
top = duckdb.sql("""
    SELECT city, round(sum(amount), 2) AS revenue, count(*) AS orders
    FROM 'data/orders.csv'
    GROUP BY city ORDER BY revenue DESC LIMIT 10
""")
print(top.limit(3).fetchall())
print(f"time {time.perf_counter() - t:.1f} s · RAM {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024 / 1e9:.2f} GB")
