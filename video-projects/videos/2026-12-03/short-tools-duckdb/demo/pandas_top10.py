import time, resource
import pandas as pd
pd.options.display.float_format = "{:,.2f}".format

t = time.perf_counter()
df = pd.read_csv("data/orders.csv")
top = (df.groupby("city")["amount"]
         .agg(revenue="sum", orders="count")
         .sort_values("revenue", ascending=False)
         .head(10))
print(top.head(3).round(2).to_string())
print(f"time {time.perf_counter() - t:.1f} s · RAM {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024 / 1e9:.2f} GB")
