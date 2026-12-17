# Draksha Kavach (द्राक्ष कवच)

Frost alerts for Nashik grape farmers, in Marathi. Built for the WeMakeDevs × AWS **Winter Hacks** hackathon.

Cold nights in December and January damage grape bunches around Nashik. Draksha Kavach checks the 48-hour forecast for each registered farmer every evening and, when a cold night is coming, emails them a Marathi alert with protective steps and a voice note.

> Work in progress: this README will grow during the hackathon.

## Stack
- **Frontend:** React + Vite on AWS Amplify Hosting (`/frontend`)
- **API:** Amazon API Gateway (HTTP API) + AWS Lambda, Python 3.12 (`/backend`)
- **Infrastructure as code:** AWS SAM (`backend/template.yaml`)

## Run locally
```powershell
cd backend
sam build
sam deploy            # uses samconfig.toml
```
```powershell
cd frontend
npm install
npm run dev
```
The frontend reads the API URL from `VITE_API_URL` (see `frontend/.env.example`).
