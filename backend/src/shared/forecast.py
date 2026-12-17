"""Hourly temperature forecast from Open-Meteo (free, no API key)."""

import json
import math
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta

from shared.config import TIMEZONE

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


class ForecastError(Exception):
    pass


def build_url(lat, lon, days=3):
    query = urllib.parse.urlencode({
        "latitude": f"{lat:.4f}",
        "longitude": f"{lon:.4f}",
        "hourly": "temperature_2m",
        "timezone": TIMEZONE,
        "forecast_days": days,
    })
    return f"{FORECAST_URL}?{query}"


def parse(payload):
    """Open-Meteo JSON -> (list of local naive datetimes, list of °C or None)."""
    try:
        hourly = payload["hourly"]
        times = [datetime.fromisoformat(t) for t in hourly["time"]]
        temps = hourly["temperature_2m"]
    except (KeyError, TypeError, ValueError) as err:
        raise ForecastError(f"Unexpected forecast format: {err}") from err
    if len(times) != len(temps):
        raise ForecastError("Forecast times and temperatures differ in length")
    return times, temps


def fetch_hourly(lat, lon, days=3, retries=3, timeout=15):
    """Fetch the hourly forecast. Retries on network errors with a short backoff."""
    url = build_url(lat, lon, days)
    last_err = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return parse(json.load(resp))
        except ForecastError:
            raise
        except (OSError, ValueError) as err:  # network errors, bad JSON
            last_err = err
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
    raise ForecastError(f"Open-Meteo unreachable after {retries + 1} tries: {last_err}")


def fake_cold_forecast(today: date, coldest_c=3.0, days=3):
    """A believable hourly forecast with a cold night tonight, for the demo button.

    Daytime peaks around 28 °C. Tonight drops to `coldest_c` just before dawn;
    tomorrow night is milder (coldest_c + 4 °C), like a cold wave easing.
    """
    high = 28.0
    # Dawn low for each day: this morning was mild, tonight (dawn of day 1) is
    # the cold one, after that the cold eases.
    dawn_low = [12.0, coldest_c] + [coldest_c + 4.0] * days

    start = datetime(today.year, today.month, today.day)
    times, temps = [], []
    for h in range(24 * days):
        ts = start + timedelta(hours=h)
        day = h // 24
        hour = ts.hour
        if 6 <= hour < 14:
            # Warming from this morning's low to the afternoon high.
            low, frac = dawn_low[day], (hour - 6) / 8
        elif hour >= 14:
            # Cooling from the high towards tomorrow's dawn low.
            low, frac = dawn_low[day + 1], 1 - (hour - 14) / 16
        else:
            # Small hours before dawn: still cooling towards this morning's low.
            low, frac = dawn_low[day], 1 - (hour + 10) / 16
        temp = low + (high - low) * (1 - math.cos(frac * math.pi)) / 2
        times.append(ts)
        temps.append(round(temp, 1))
    return times, temps
