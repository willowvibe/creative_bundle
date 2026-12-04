import calendar
import csv

with open("data/upi_monthly.csv") as f:
    rows = {row["month"]: float(row["volume_mn"]) / 10 for row in csv.DictReader(f)}

for month in ["2026-01", "2026-02", "2024-10", "2024-11"]:
    year, mon = map(int, month.split("-"))
    days = calendar.monthrange(year, mon)[1]
    total = rows[month]
    print(f"{month}: {total:,.0f} crore in {days} days = {total / days:.1f} crore a day")
