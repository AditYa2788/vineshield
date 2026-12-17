// Client-side copy of backend/src/shared/risk.py + forecast.py, used only by the
// mock API (before the AWS backend is deployed). Keep the two in step.

export const DEFAULT_THRESHOLDS = { watch_c: 10, warning_c: 7, severe_c: 4 };
export const LEVELS = ["watch", "warning", "severe"];
const NIGHT_START_HOUR = 18;
const NIGHT_END_HOUR = 8;

export function levelRank(level) {
  return level ? LEVELS.indexOf(level) + 1 : 0;
}

export function classify(tempC, t = DEFAULT_THRESHOLDS) {
  if (tempC <= t.severe_c) return "severe";
  if (tempC <= t.warning_c) return "warning";
  if (tempC <= t.watch_c) return "watch";
  return null;
}

// "2026-12-18" for a Date, in IST.
export function istDateString(date = new Date()) {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" }).format(date);
}

export function addDays(dateStr, days) {
  const d = new Date(`${dateStr}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + days);
  return d.toISOString().slice(0, 10);
}

// Evening date a local "YYYY-MM-DDTHH:MM" timestamp's night belongs to, or null.
function nightOf(ts) {
  const day = ts.slice(0, 10);
  const hour = Number(ts.slice(11, 13));
  if (hour >= NIGHT_START_HOUR) return day;
  if (hour < NIGHT_END_HOUR) return addDays(day, -1);
  return null;
}

export function evaluateNights(times, temps, today, t = DEFAULT_THRESHOLDS, nights = 2) {
  const wanted = Array.from({ length: nights }, (_, i) => addDays(today, i));
  const coldest = new Map();
  times.forEach((ts, i) => {
    const temp = temps[i];
    if (temp == null) return;
    const night = nightOf(ts);
    if (!wanted.includes(night)) return;
    const prev = coldest.get(night);
    if (!prev || temp < prev.temp) coldest.set(night, { temp, ts });
  });
  return wanted
    .filter((n) => coldest.has(n))
    .map((n) => {
      const { temp, ts } = coldest.get(n);
      return {
        night_of: n,
        min_temp_c: Math.round(temp * 10) / 10,
        coldest_at: ts.slice(0, 16),
        level: classify(temp, t),
      };
    });
}

export async function fetchHourly(lat, lon) {
  const params = new URLSearchParams({
    latitude: lat.toFixed(4),
    longitude: lon.toFixed(4),
    hourly: "temperature_2m",
    timezone: "Asia/Kolkata",
    forecast_days: "3",
  });
  const resp = await fetch(`https://api.open-meteo.com/v1/forecast?${params}`);
  if (!resp.ok) throw new Error(`Open-Meteo HTTP ${resp.status}`);
  const json = await resp.json();
  return { times: json.hourly.time, temps: json.hourly.temperature_2m };
}
