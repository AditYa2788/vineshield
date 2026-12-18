# VineShield

Frost alerts for Nashik grape farmers, in Marathi. Built for the WeMakeDevs × AWS **Winter Hacks** hackathon.

Cold nights in December and January damage grape bunches around Nashik. VineShield checks the 48-hour forecast for each registered farmer every evening and, when a cold night is coming, emails them a Marathi alert with protective steps and a voice note.

> Work in progress: this README will grow during the hackathon.

## Stack
- **Frontend:** React + Vite on AWS Amplify Hosting (`/frontend`)
- **API:** Amazon API Gateway (HTTP API) + AWS Lambda, Python 3.12 (`/backend`)
- **Infrastructure as code:** AWS SAM (`backend/template.yaml`)

## Frontend
- Marathi first, with Hindi and English; mobile-first with large text.
- **Register:** name, village (list or a tap on an OpenStreetMap map), email and alert language.
- **Dashboard:** risk for tonight and tomorrow night from the live forecast, the alert history, and a **"Simulate a cold night"** button that runs the full alert with a fake 3 °C forecast.
- Without `VITE_API_URL` the app runs in **demo mode**: a mock API in the browser that follows [docs/api.md](docs/api.md) and still reads the real Open-Meteo forecast.

## How the risk is worked out
- The forecast is Open-Meteo's **hourly** temperature for the farmer's location (free, no key).
- A "night" runs from 6 pm to 8 am the next morning (IST). The coldest hour is usually just before dawn, so the night's risk uses the lowest hourly temperature in that window, not the calendar day's minimum.
- Risk levels use these default thresholds for that minimum temperature $T_{\min}$. They are **indicative** and can be changed through environment variables (`RISK_WATCH_C`, `RISK_WARNING_C`, `RISK_SEVERE_C`):

| Level | Condition |
|---|---|
| Watch | $T_{\min} \le 10\,^\circ\mathrm{C}$ |
| Warning | $T_{\min} \le 7\,^\circ\mathrm{C}$ |
| Severe | $T_{\min} \le 4\,^\circ\mathrm{C}$ |

## The nightly check
EventBridge Scheduler starts the `checker` Lambda every day at 18:00 IST. For each farmer it reads the forecast for tonight and tomorrow night and saves an alert for the riskier night. A night gets a second alert only if its risk got worse, so the two looks at each night don't send duplicates. Farms within about 1 km share one forecast call. Run it by hand without saving anything:

```powershell
aws lambda invoke --function-name <CheckerFunctionName output> --cli-binary-format raw-in-base64-out --payload '{"dry_run": true}' out.json
```

## Advice comes only from a vetted list
`backend/src/shared/data/advice.json` holds every protective action VineShield can send, in Marathi, Hindi and English, each with its source. The agronomy follows ICAR-NRC Grapes weekly advisories. Entries marked `"vetted": false` are kept for review and are never sent. The AI may only choose and phrase actions from this list; the code rejects any other choice.

## AI text and voice note
- **Amazon Bedrock (Claude Haiku)** gets the risk data and the vetted actions allowed at that level. It returns a short message and 2–4 action **ids**. The code checks the ids against `advice.json`, checks that the message states the right temperature and is short, and shows the action wording from `advice.json`, never the model's. If Bedrock is unavailable or its reply fails a check, the alert uses template text and the default picks, so an alert always goes out. Each alert records `written_by: bedrock | template`.
- **Amazon Polly** has no Marathi voice, so the voice note is in Hindi (Kajal, neural): the alert plus the numbered steps. MP3s live in a private S3 bucket (deleted after 30 days) and the API returns short-lived presigned URLs.

## Email
**Amazon SES** emails each alert in the farmer's language: the risk, the steps, and a link to their dashboard (which has the voice note). SES starts in sandbox mode, so it only delivers to verified addresses; other sends fail quietly and the alert is kept with `emailed: false`. The sender is a deploy-time parameter, so no address is stored in the repo:

```powershell
sam deploy --parameter-overrides SenderEmail=<your SES-verified address>
```

## Data
- `backend/src/shared/data/villages.json`: 23 grape-belt towns and taluka headquarters in Nashik district. Coordinates come from the Open-Meteo Geocoding API (GeoNames data, CC BY 4.0); `backend/scripts/build_villages.py` rebuilds the file.

## Run locally
```powershell
cd backend
py -3.12 -m unittest discover -s tests -t .     # run the tests
py -3.12 scripts/check_forecast.py              # real forecast risk for a few villages
sam build
sam deploy                                      # uses samconfig.toml
```
```powershell
cd frontend
npm install
npm run dev
```
The frontend reads the API URL from `VITE_API_URL` (see `frontend/.env.example`).
