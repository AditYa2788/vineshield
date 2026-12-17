"""Turn an hourly temperature forecast into per-night frost risk."""

from datetime import date, datetime, timedelta

from shared.config import NIGHT_END_HOUR, NIGHT_START_HOUR, Thresholds

LEVELS = ["watch", "warning", "severe"]  # in increasing order of danger


def level_rank(level):
    """0 for no risk, then 1, 2, 3 for watch, warning, severe."""
    return 0 if level is None else LEVELS.index(level) + 1


def classify(min_temp_c, thresholds: Thresholds):
    """Risk level for a night's minimum temperature, or None if no risk."""
    if min_temp_c <= thresholds.severe_c:
        return "severe"
    if min_temp_c <= thresholds.warning_c:
        return "warning"
    if min_temp_c <= thresholds.watch_c:
        return "watch"
    return None


def night_of(ts: datetime):
    """The evening date a timestamp's night belongs to, or None if it is daytime.

    02:00 on 19 Dec belongs to the night of 18 Dec.
    """
    if ts.hour >= NIGHT_START_HOUR:
        return ts.date()
    if ts.hour < NIGHT_END_HOUR:
        return ts.date() - timedelta(days=1)
    return None


def evaluate_nights(times, temps, thresholds: Thresholds, today: date, nights=2):
    """Risk for tonight and the following nights.

    times: local naive datetimes (hourly); temps: matching temperatures in °C
    (None values are skipped). Returns a list, one entry per night starting
    with tonight, each a dict with night_of, min_temp_c, coldest_at and level.
    A night with no forecast hours is left out.
    """
    wanted = [today + timedelta(days=i) for i in range(nights)]
    coldest = {}  # night date -> (temp, timestamp)
    for ts, temp in zip(times, temps):
        if temp is None:
            continue
        night = night_of(ts)
        if night not in wanted:
            continue
        if night not in coldest or temp < coldest[night][0]:
            coldest[night] = (temp, ts)

    result = []
    for night in wanted:
        if night not in coldest:
            continue
        temp, ts = coldest[night]
        result.append({
            "night_of": night.isoformat(),
            "min_temp_c": round(temp, 1),
            "coldest_at": ts.isoformat(timespec="minutes"),
            "level": classify(temp, thresholds),
        })
    return result


def worst_night(nights):
    """The night with the highest risk (earliest wins a tie), or None if all clear."""
    risky = [n for n in nights if n["level"] is not None]
    if not risky:
        return None
    return max(risky, key=lambda n: (level_rank(n["level"]), -nights.index(n)))
