import polars as pl

df = pl.read_csv("data/orders.csv")
top = (df.group_by("city").agg(revenue=pl.col("amount").sum())
         .sort("revenue", descending=True).head(10))
print(top)
