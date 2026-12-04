import csv


def load_months(path):
    months = []
    with open(path) as f:
        for row in csv.DictReader(f):
            months.append({
                "month": row["month"],
                "payments": float(row["volume_mn"]) / 10,  # million -> crore
                "rupees_cr": float(row["value_cr"]),
            })
    return months


def average_payment(m):
    return m["rupees_cr"] / m["payments"]  # crore / crore = rupees


months = load_months("data/upi_monthly.csv")
print(len(months), "months:", months[0]["month"], "to", months[-1]["month"])

# Q1: how much did UPI grow?
first = next(m for m in months if m["month"] == "2018-11")
last = months[-1]
print(f"Growth since {first['month']}: {last['payments'] / first['payments']:.0f}x")

# Q2: which was the biggest month?
biggest = max(months, key=lambda m: m["payments"])
print(f"Biggest month: {biggest['month']}, {biggest['payments']:,.0f} crore payments")

# Q3: how big is an average payment?
for m in months:
    if m["month"].endswith("-11") and m["month"] >= "2021":
        print(m["month"], f"₹{average_payment(m):,.0f}")
