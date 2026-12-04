"""Client for the forecast provider (v2 JSON API)."""
from __future__ import annotations

import json
import os
import time

CITIES = ["pune", "goa", "mumbai", "delhi", "chennai", "kolkata", "bengaluru", "hyderabad",
          "jaipur", "lucknow", "kochi", "indore"]


class RateLimited(Exception):
    pass


def _get(path: str) -> dict:
    """GET a provider endpoint. Offline mode reads fixtures from tests/fixtures/."""
    if os.environ.get("WEATHER_OFFLINE") == "1":
        name = path.strip("/").replace("/", "_") + ".json"
        here = os.path.dirname(__file__)
        with open(os.path.join(here, "..", "..", "tests", "fixtures", name)) as fh:
            return json.load(fh)
    raise RuntimeError("provider only reachable on the office VPN")


def forecast(city: str, retries: int = 3) -> dict:
    """Return {"city", "temp", "humidity"} for one city."""
    for attempt in range(retries):
        try:
            raw = _get(f"/v2/forecast/{city}")
            return {"city": city, "temp": raw["temp"], "humidity": raw["humidity"]}
        except RateLimited:
            time.sleep(2 ** attempt)
    raise RateLimited(city)
