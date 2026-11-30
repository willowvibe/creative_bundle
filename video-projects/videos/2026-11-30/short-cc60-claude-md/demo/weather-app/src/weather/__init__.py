"""Tiny weather helpers for the CLAUDE.md demo."""
import os
import socket


def c_to_f(c: float) -> float:
    return c * 9 / 5 + 32


def fetch_temp(city: str) -> float:
    """Current temperature in °C. Offline mode returns fixtures (used by the test suite)."""
    if os.environ.get("WEATHER_OFFLINE") == "1":
        return {"pune": 24.0, "goa": 30.0}[city.lower()]
    # Real API host is only reachable on the office VPN.
    socket.create_connection(("10.255.255.1", 443), timeout=2)
    raise RuntimeError("unreachable")
