"""Settings read from environment variables, with safe defaults.

The risk thresholds are indicative, not agronomic limits: change them in
template.yaml (or the Lambda's environment) without touching code.
"""

import os
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(frozen=True)
class Thresholds:
    watch_c: float = 10.0
    warning_c: float = 7.0
    severe_c: float = 4.0

    def __post_init__(self):
        if not (self.watch_c > self.warning_c > self.severe_c):
            raise ValueError(
                "Thresholds must satisfy watch > warning > severe, got "
                f"{self.watch_c} / {self.warning_c} / {self.severe_c}"
            )


def load_thresholds(env=None):
    env = os.environ if env is None else env
    return Thresholds(
        watch_c=float(env.get("RISK_WATCH_C", 10.0)),
        warning_c=float(env.get("RISK_WARNING_C", 7.0)),
        severe_c=float(env.get("RISK_SEVERE_C", 4.0)),
    )


# A "night" runs from NIGHT_START_HOUR on one day to NIGHT_END_HOUR the next
# morning (local time, Asia/Kolkata). The coldest hour is usually just before dawn.
NIGHT_START_HOUR = 18
NIGHT_END_HOUR = 8
TIMEZONE = "Asia/Kolkata"  # name Open-Meteo uses for local times

# India has no daylight saving, so a fixed offset is exact and needs no tz database
# (Windows Python ships without one).
IST = timezone(timedelta(hours=5, minutes=30))


def today_ist(now=None):
    return (now or datetime.now(IST)).astimezone(IST).date()


def now_ist_string(now=None):
    """Current IST time as "2026-12-18T19:05:12" (no offset), the API's time format."""
    local = (now or datetime.now(IST)).astimezone(IST)
    return local.replace(tzinfo=None).isoformat(timespec="seconds")
