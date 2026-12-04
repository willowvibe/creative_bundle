"""Nightly job: pull the forecast for every city and write the dashboard CSV."""
from __future__ import annotations

import csv
import logging

from .api import CITIES, forecast

log = logging.getLogger("nightly")


def run(out_path: str = "dashboard.csv") -> int:
    rows = []
    for city in CITIES:
        log.info("fetching %s", city)
        rows.append(forecast(city))
    with open(out_path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["city", "temp", "humidity"])
        writer.writeheader()
        writer.writerows(rows)
    log.info("wrote %d rows to %s", len(rows), out_path)
    return len(rows)
