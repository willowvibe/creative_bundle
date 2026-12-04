"""Write weather-app/logs/nightly.log: a long, noisy log with one buried root cause.

The provider renamed the field "temp" to "temp_c" at 01:15:00 (announced only in a WARN line about a
deprecation header ~1,000 lines earlier); the job crashes later with KeyError: 'temp'. Deterministic (seed 7).
"""
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(7)
CITIES = ["pune", "goa", "mumbai", "delhi", "chennai", "kolkata", "bengaluru", "hyderabad",
          "jaipur", "lucknow", "kochi", "indore"]
t = datetime(2026, 11, 28, 1, 0, 0)
lines = []


def emit(level, logger, msg):
    global t
    t += timedelta(milliseconds=random.randint(40, 1400))
    lines.append(f"{t:%Y-%m-%d %H:%M:%S},{t.microsecond // 1000:03d} {level:<5} {logger}: {msg}")


emit("INFO", "nightly", "job start (build 4.2.1, host etl-02)")
for night_pass in range(40):
    for city in CITIES:
        emit("INFO", "nightly", f"fetching {city}")
        emit("DEBUG", "http", f"GET https://api.forecast.example/v2/forecast/{city} -> 200 "
                              f"({random.randint(80, 900)} ms, {random.randint(400, 900)} B)")
        if random.random() < 0.08:
            emit("WARN", "http", f"429 rate limited on {city}, retry in {2 ** random.randint(0, 2)} s")
        if random.random() < 0.05:
            emit("DEBUG", "cache", f"cache miss {city} (ttl expired)")
        emit("DEBUG", "parse", f"{city}: temp={random.uniform(14, 36):.1f} humidity={random.randint(30, 95)}")
    if night_pass == 9:
        emit("WARN", "http", "response header Deprecation: field 'temp' will be renamed to 'temp_c' "
                             "at 01:15:00 today (see provider changelog)")
    emit("INFO", "nightly", f"pass {night_pass + 1}/40 ok")
    if t >= datetime(2026, 11, 28, 1, 15, 0):
        break
for city in CITIES[:5]:
    emit("INFO", "nightly", f"fetching {city}")
    emit("DEBUG", "http", f"GET https://api.forecast.example/v2/forecast/{city} -> 200 "
                          f"({random.randint(80, 900)} ms, {random.randint(400, 900)} B)")
emit("ERROR", "nightly", "job failed")
lines += [
    "Traceback (most recent call last):",
    '  File "/srv/weather/src/weather/nightly.py", line 16, in run',
    "    rows.append(forecast(city))",
    '  File "/srv/weather/src/weather/api.py", line 31, in forecast',
    '    return {"city": city, "temp": raw["temp"], "humidity": raw["humidity"]}',
    "KeyError: 'temp'",
]
emit("INFO", "nightly", "exit code 1")
out = Path(__file__).parent / "weather-app" / "logs" / "nightly.log"
out.write_text("\n".join(lines) + "\n")
print(out, len(lines), "lines")
