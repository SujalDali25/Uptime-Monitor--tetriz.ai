# Product Requirements Document (PRD)

## What we're building
A lightweight full-stack uptime monitor that periodically pings URLs and displays UP/DOWN status + response times. SINGLE Python container serving API + static frontend.

## Target user
Internal engineering team at an early-stage startup

## Scale
Strict MVP — a few dozen URLs max, pinged every 60 seconds

## Core features
1. **F1: URL Registration** — add/remove URLs via API, prevent duplicates
2. **F2: Automated Pinging** — background scheduler pings all URLs every 60s, records HTTP status code, response time in ms, timestamp, handles connection failures gracefully (timeout, DNS failure → mark DOWN with status_code=0)
3. **F3: Status Dashboard** — vanilla HTML/CSS/JS page listing all URLs with UP (green)/DOWN (red), latest response time, last checked timestamp, auto-refreshes every 10 seconds via fetch, add/remove URLs from UI
4. **F4: Ping History** — API endpoint for historical results per URL (frontend not required for MVP)
5. **F5: Containerization** — single `docker compose up --build` launches ONE container that serves everything

## Non-goals
- no auth
- no alerting
- no SSL monitoring
- no multi-region
- no charts on frontend
- no rate limiting
- no production security hardening
- NO React/Vite/TypeScript/Nginx/build step

## Success criteria
1. docker compose working
2. correct UP/DOWN detection
3. add/remove from UI
4. real-time reflection
5. single container serves both API and UI

## Verification test
- https://example.com must show UP
- https://thisdoesnotexist12345.invalid must show DOWN
- steps must be in README
