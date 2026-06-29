
# AI-Powered Cyber Security Scanner

## Features
- Website scanning (headers/forms/inputs/cookies/scripts heuristics)
- SQL Injection detection
- XSS detection
- Security score + risk level
- AI security report (OpenAI if configured, otherwise rule-based)
- Authenticated scan history
- Report retrieval

## Architecture
- Frontend: React (Vite) deployed on Netlify
- Backend: FastAPI deployed on Render/Railway
- DB: SQLite (default, configurable via `DATABASE_URL`)
- Auth: JWT + bcrypt
- AI: OpenAI integration with rule-based fallback

## Local setup

### Backend
1. `cd backend`
2. `python -m venv .venv`
3. Activate venv
4. `pip install -r requirements.txt`
5. Set env vars (see below)
6. `uvicorn app.main:app --host 0.0.0.0 --port 10000`

Env vars (example):
- `DATABASE_URL=sqlite:///./app.db`
- `JWT_SECRET=dev-insecure-change-me`
- `OPENAI_API_KEY=` (optional)
- `OPENAI_MODEL=gpt-4o-mini`

### Frontend
1. `cd frontend`
2. `npm install`
3. `cp .env.example .env`
4. `npm run dev`

## Netlify deployment
- Uses `frontend/netlify.toml`
- Build command: `npm run build`
- Publish: `dist`
- SPA redirect to `/index.html`

## Backend deployment (Render)
- Uses `backend/render.yaml`
- Start: `uvicorn app.main:app --host 0.0.0.0 --port 10000`

## API
- `POST /register`
- `POST /login`
- `POST /scan`
- `GET /history`
- `GET /report/{id}`



# Radar-AI-Scan-and-Detect-risks-before-attackers-do
AI Security Scanner — An intelligent vulnerability assessment platform that analyzes websites, detects security risks, and generates AI-powered penetration testing reports with actionable fixes.
>>>>>>> f947e1d42282c5b546e7925b6c7ab7e2303ecb6c
