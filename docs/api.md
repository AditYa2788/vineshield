# VineShield API

Base URL: the `ApiUrl` output of `sam deploy` (frontend: `VITE_API_URL`).
All bodies are JSON (UTF-8). Times are IST (`Asia/Kolkata`), ISO 8601 without offset.

## `POST /farmers`
Register a farmer.

Request:
```json
{
  "name": "Ramesh Patil",
  "email": "ramesh@example.com",
  "lang": "mr",
  "village_id": "niphad",
  "lat": 20.0794,
  "lon": 74.1093,
  "place_name": "Niphad"
}
```
- `lang`: `mr` (default), `hi` or `en`.
- Either `village_id` (from `villages.json`, then `lat`/`lon` may be omitted) or `lat` + `lon` from a map click. A map point must lie inside lat 19.3–21.1, lon 73.3–74.9 **and** within 30 km of a village in `villages.json`; the box alone would let in parts of neighbouring districts.
- `place_name`: an English label (village name, or "Near <village>" for a map click). The frontend shows its own translated label, built from `village_id` or the nearest village.

Response `201`: `{ "farmer": Farmer }`
Errors `400`: `{ "error": "code", "message": "..." }` with codes `invalid_name`, `invalid_email`, `invalid_lang`, `invalid_location`.

## `GET /farmers/{id}`
Response `200`:
```json
{
  "farmer": Farmer,
  "thresholds": { "watch_c": 10, "warning_c": 7, "severe_c": 4 },
  "nights": [Night, Night],
  "alerts": [Alert, ...]
}
```
`nights`: tonight and tomorrow night from the live forecast (may be `[]` if Open-Meteo is down).
`alerts`: newest first.
Errors: `404` `{ "error": "not_found" }`.

## `POST /farmers/{id}/simulate`
Runs the full alert pipeline with a fake cold forecast (coldest 3 °C tonight).
Response `201`: `{ "alert": Alert }`

## Types
```text
Farmer = { id, name, email, lang, village_id | null, place_name, lat, lon, created_at }

Night  = { night_of: "2026-12-18",        // evening date the night starts
           min_temp_c: 6.4,
           coldest_at: "2026-12-19T06:00",
           level: "watch" | "warning" | "severe" | null }

Alert  = { id, created_at, night_of, level, min_temp_c, coldest_at,
           lang,                      // language of `message`
           message,                   // alert text written by Bedrock (or a template)
           actions: [{ id, text }],   // 2-4 vetted actions, `text` in `lang`
           audio_url | null,          // presigned S3 URL of the Hindi voice note
           emailed: bool,
           simulated: bool }
```
