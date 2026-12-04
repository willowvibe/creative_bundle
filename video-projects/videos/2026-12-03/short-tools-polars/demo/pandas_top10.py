import pandas as pd

df = pd.read_csv("data/orders.csv")
top = (df.groupby("city")["amount"].agg(revenue="sum")
         .sort_values("revenue", ascending=False).head(10))
print(top)
