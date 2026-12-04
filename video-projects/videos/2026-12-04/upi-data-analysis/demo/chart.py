# /// script
# dependencies = ["matplotlib"]
# ///
import csv

import matplotlib.pyplot as plt

months, payments = [], []
with open("data/upi_monthly.csv") as f:
    for row in csv.DictReader(f):
        if row["month"] >= "2019-01":
            months.append(row["month"])
            payments.append(float(row["volume_mn"]) / 10)  # crore

plt.figure(figsize=(10, 5))
plt.plot(months, payments)
plt.xticks(months[::12])
plt.title("UPI payments per month (crore)")
plt.savefig("upi_chart.png", dpi=150)
print("saved upi_chart.png")
