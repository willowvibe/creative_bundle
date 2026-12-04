import polars as pl

top = (pl.scan_csv("data/orders.csv")
         .group_by("city").agg(revenue=pl.col("amount").sum())
         .sort("revenue", descending=True).head(10)
         .collect())
print(top)
