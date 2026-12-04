---
name: add-helper
description: House rules for adding a new helper or conversion function to the weather package. Use whenever a helper is added to src/weather.
---

# Adding a weather helper

1. Type hints, and a docstring with a doctest example (`>>> f_to_c(212)` then `100.0`).
2. Round the result to 1 decimal place.
3. Add a test in `tests/test_weather.py` with a normal value and a negative value.
4. Add a row to the Helpers table in `README.md`.
5. Run `WEATHER_OFFLINE=1 uv run pytest -q --doctest-modules src tests` and show the result.
