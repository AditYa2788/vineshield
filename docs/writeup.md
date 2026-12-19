# VineShield: cold-wave alerts for Nashik grape farmers

**Live:** https://vineshield.amplify.app · **Code:** https://github.com/AditYa2788/vineshield

## The problem
Nashik district is India's biggest grape-growing region, and its harvest runs through winter. True frost, with ice at 0 °C, is rare here. The danger is the cold wave: unlike frost in colder wine regions, it hurts Nashik's grapes well above freezing, because the fruit is already on the vine. A cold night in December or January can crack berries, slow ripening and invite disease, and a single bad night can cost a farmer a large share of a season's income. Farmers usually learn about a cold wave from the news or the morning after it hits, when it is too late to irrigate, spray or check the vines. Forecasts that could warn them exist, but they are in English, on generic weather apps, and say nothing about what a grape grower should actually do.

## What VineShield does
A farmer registers once, in Marathi by default (Hindi and English are options): name, email, and their village, picked from a list or by tapping their vineyard on a map.

Every evening at 6 pm, VineShield reads the hourly forecast for the next two nights at each farm. If a night's lowest temperature is forecast to cross a threshold (indicative defaults: 10 °C Watch, 7 °C Warning, 4 °C Severe), the farmer gets an alert:
- **In their language:** where, which night, how cold, and how serious.
- **2–4 protective steps** taken only from a fixed list adapted from ICAR-National Research Centre for Grapes advisories. Nothing in the system, including the AI, can add advice that is not on that list.
- **A voice note in Hindi**, for farmers who prefer listening to reading. AWS has no Marathi voice, and Hindi is widely understood around Nashik.
- **By email**, and in the history on their dashboard, which also shows the risk for tonight and tomorrow night.

A **"Simulate a cold night"** button runs the whole pipeline with a fake 3 °C forecast, so the full alert can be shown on any day.

## How it's built on AWS
Everything is serverless, runs in one region, and (apart from the Amplify app) is defined in one AWS SAM template.

- **AWS Amplify Hosting** builds and serves the React site from GitHub on every push.
- **Amazon API Gateway (HTTP API) + AWS Lambda (Python 3.12)** handle registration, the dashboard and the demo button. CORS only allows the site, and the API is throttled.
- **Amazon EventBridge Scheduler** starts a second Lambda, the checker, at 18:00 IST every day. It looks at every farm, shares forecast calls between nearby farms, and only alerts again for a night if the risk got worse.
- **Amazon DynamoDB** stores farmers and their alert history.
- **Amazon Bedrock (Claude Haiku)** is given the risk data and the vetted steps allowed at that level, and returns a short message and the **ids** of 2–4 steps. The code checks the ids against the list and checks the message states the right temperature; the step wording the farmer sees always comes from the vetted file. If Bedrock is unavailable or its reply fails a check, the alert uses template text, so an alert always goes out.
- **Amazon Polly** (Kajal, neural, Hindi) records the voice note into a private **Amazon S3** bucket; the dashboard plays it through short-lived presigned links, and files expire after 30 days.
- **Amazon SES** emails the alert with a link to the dashboard.
- **AWS Budgets** keeps a $1 alert on the account; the whole system sits inside the free tier.

**Bedrock status:** our new AWS account was refused Bedrock model calls ("Operation not allowed") during the hackathon, a restriction AWS places on some new accounts; we asked AWS Support to lift it. The Bedrock step is deployed and covered by tests, and until access is granted the alerts use the vetted template text. *(Update this paragraph if access arrives before submission.)*

## Design choices
- **Safety over fluency.** An LLM must never invent farming advice, so it only chooses from a vetted list and its output is validated. A wrong spray recommendation could do more harm than the cold.
- **Nights, not days.** The cold peaks just before dawn, so a "night" runs from 6 pm to 8 am and uses the coldest hour, not the calendar day's minimum.
- **Thresholds are configuration**, not code, and the UI says they are indicative: sensitivity depends on the vine's stage and variety.
- **Email, not SMS.** Commercial SMS in India needs DLT registration that couldn't be done in the hackathon window.
- **Built for phones:** Marathi first, large text, farmer-style times ("पहाटे ६", 6 at dawn) and Devanagari digits.

## What's next
Moving SES out of sandbox so any farmer can be emailed, WhatsApp delivery, alerts for unseasonal rain and hail (which cause bigger losses in some seasons, and use the same pipeline with a new rule on Open-Meteo's rain forecast), a Marathi voice once one is available, and tuning thresholds per grape variety with agronomists.

## AI tools used
- **Claude Code** (Anthropic, Claude Opus model): pair-programmed most of the code, the SAM template, tests and documentation, and walked through the AWS setup. All AWS resources were created on our own account with our approval at each step.
- **Amazon Bedrock, Claude Haiku**: part of the product itself (alert wording and step choice, as described above).
- *(Add any other AI tools you used, for example for the video or translations.)*

## Credits
Forecast and geocoding: Open-Meteo (CC BY 4.0, GeoNames data). Map: OpenStreetMap contributors (ODbL), Leaflet, react-leaflet. Protective steps adapted from ICAR-NRC Grapes advisories. Font: Mukta (SIL OFL).
