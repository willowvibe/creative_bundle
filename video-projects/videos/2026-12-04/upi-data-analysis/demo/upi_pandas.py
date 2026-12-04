# /// script
# dependencies = ["pandas"]
# ///
import pandas as pd

df = pd.read_csv("data/upi_monthly.csv", index_col="month")
df["payments"] = df["volume_mn"] / 10  # crore
df["avg_payment"] = df["value_cr"] / df["payments"]  # rupees each

print("Growth:", round(df.payments.iloc[-1] / df.payments["2018-11"]), "x")
print("Biggest month:", df.payments.idxmax(), round(df.payments.max()))
print(df.loc[df.index.str.endswith("-11") & (df.index >= "2021"), "avg_payment"].round())
