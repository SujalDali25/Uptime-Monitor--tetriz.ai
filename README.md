# Uptime Monitor

A lightweight full-stack uptime monitor that periodically pings URLs and displays UP/DOWN status with response times. Single Python container serving both API and static frontend.

## 1-Line Setup

```bash
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

## Testing Steps

1. Run `docker compose up --build` and wait for the container to start
2. Open [http://localhost:8000](http://localhost:8000) — the dashboard loads with two seed URLs
3. Wait ~10 seconds for the first ping cycle to complete (scheduler runs immediately on startup)
4. **Verify UP detection**: `https://example.com` should show a green **UP** badge with a response time (typically 40-100ms)
5. **Verify DOWN detection**: `https://thisdoesnotexist12345.invalid` should show a red **DOWN** badge with 10000ms response time
6. **Add a URL**: Enter `https://google.com` in the input field and click "Add URL" — it appears as PENDING, then turns UP after the next ping cycle (60s)
7. **Delete a URL**: Click the red "Delete" button on any row — it disappears immediately
8. **Auto-refresh**: The "Last synced" timestamp in the header updates every 10 seconds automatically
9. **API docs**: Visit [http://localhost:8000/docs](http://localhost:8000/docs) for the auto-generated Swagger UI

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/urls` | Register a new URL to monitor |
| GET | `/api/urls` | List all URLs with latest status |
| GET | `/api/urls/{id}/history` | Get ping history for a URL |
| DELETE | `/api/urls/{id}` | Remove a URL from monitoring |

## Architecture

Single Docker container running FastAPI on port 8000:
- **API routes** at `/api/urls`
- **Static dashboard** served at `/` (vanilla HTML/CSS/JS)
- **APScheduler** runs pings every 60 seconds in-process
- **SQLite** database persisted to `./data/` via Docker volume

## Tech Stack

- **Backend**: FastAPI, httpx, APScheduler, SQLAlchemy + aiosqlite
- **Frontend**: Vanilla HTML + CSS + JavaScript (3 files, zero build step)
- **Database**: SQLite (file-based, zero config)
- **Container**: Docker + Docker Compose (single service)

## Deployment Sketch

For production, deploy the single container to a managed container service:

```
┌──────────────────────────────────┐
│  Cloud Provider                  │
│                                  │
│  ┌────────────────────────────┐  │
│  │  ECS Fargate / Cloud Run   │  │
│  │  ┌──────────────────────┐  │  │
│  │  │  uptime-monitor:8000 │  │  │
│  │  │  (FastAPI + frontend) │  │  │
│  │  └──────────────────────┘  │  │
│  │                            │  │
│  │  EFS / Cloud Storage       │  │
│  │  (SQLite persistence)      │  │
│  └────────────────────────────┘  │
│                                  │
│  ALB / Cloud Load Balancer       │
│  → HTTPS termination             │
│  → Route to container :8000      │
└──────────────────────────────────┘
```

**AWS ECS Fargate**: Push image to ECR, create a task definition with 0.25 vCPU / 512MB RAM, mount an EFS volume for SQLite persistence, place behind an ALB with HTTPS.

**GCP Cloud Run**: Push image to Artifact Registry, deploy with `gcloud run deploy --port 8000`, mount a Cloud Storage FUSE volume for the SQLite file. Cloud Run handles scaling and HTTPS automatically.

For anything beyond a few dozen URLs, swap SQLite for a managed PostgreSQL (RDS/Cloud SQL) — the SQLAlchemy ORM makes this a one-line connection string change.
