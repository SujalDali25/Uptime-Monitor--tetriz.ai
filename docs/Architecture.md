# Architecture

## System Diagram
```text
  ┌─────────────────────────────────────┐
  │         Docker Compose              │
  │                                     │
  │  ┌───────────────────────────────┐  │
  │  │    FastAPI (:8000)            │  │
  │  │                               │  │
  │  │  /api/urls    → API routes    │  │
  │  │  /            → frontend/     │  │
  │  │  /*.css,/*.js → frontend/     │  │
  │  │                               │  │
  │  │  APScheduler (background)     │  │
  │  │       │                       │  │
  │  │       ▼                       │  │
  │  │  SQLite (file in /app/data/)  │  │
  │  └───────────────────────────────┘  │
  │                                     │
  │  Port 8000 → localhost:8000         │
  └─────────────────────────────────────┘
```

## Flows
- **URL Registration Flow**: user clicks Add in UI → JS fetch POST /api/urls → FastAPI validates → inserts into DB → returns URL object → JS refreshes list → next scheduler cycle picks it up
- **Ping Execution Flow**: APScheduler fires every 60s → queries all URLs → httpx async GET with 10s timeout → response_time_ms = end - start → is_up = (status_code is not None and status_code < 400) → on error: is_up=False, status_code=0, response_time=timeout ms → insert ping_results → UI polls GET /api/urls every 10s
- **Data flow**: SQLite ←→ FastAPI ←→ Browser (all same origin, zero CORS)

## Tech Stack
| Technology | Choice | Why |
|------------|--------|-----|
| Backend + Frontend serving | FastAPI (Python 3.11) | async native, auto-docs, StaticFiles mount, single process serves everything |
| HTTP Client | httpx | async HTTP client for pinging |
| Scheduler | APScheduler | in-process background scheduler |
| Database | SQLite via SQLAlchemy + aiosqlite | zero config, file-based, no external DB container |
| Frontend | Vanilla HTML + CSS + JavaScript | zero build step, zero dependencies, served directly by FastAPI |
| Containerization | Docker + Docker Compose | single service, single container |
| Language | Python (backend), JavaScript (frontend — plain JS, NO TypeScript) | |

## Folder and File Structure
```text
uptime-monitor/
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py              # FastAPI app, StaticFiles mount for /frontend, startup event
│   ├── database.py          # SQLAlchemy async engine, session, Base
│   ├── models.py            # URL and PingResult ORM models
│   ├── schemas.py           # Pydantic request/response models
│   ├── routers/
│   │   └── urls.py          # URL CRUD endpoints
│   ├── services/
│   │   └── pinger.py        # Ping logic with httpx, APScheduler setup
│   └── seed.py              # Seed example.com + broken URL on startup
├── frontend/
│   ├── index.html           # Single page dashboard
│   ├── style.css            # Dark theme, green/red status, clean table
│   └── app.js               # Fetch API calls, polling, DOM manipulation
├── docs/
│   ├── PRD.md
│   ├── Architecture.md
│   ├── Rules.md
│   ├── Phases.md
│   └── Memory.md
├── docker-compose.yml
├── .gitignore
├── AI_LOG.md
└── README.md
```

## ADRs (Architecture Decision Records)
- **ADR-1: Single container (FastAPI serves static) vs multi-container (React+Nginx+Backend)** → Single container. Eliminates CORS, Nginx config, Node build pipeline, TypeScript compilation. For 3 plain frontend files, a build step is absurd.
- **ADR-2: Vanilla JS vs React** → Vanilla JS. The UI is a table with a form. React adds 40MB of node_modules for zero benefit at this scale.
- **ADR-3: SQLite vs PostgreSQL** → SQLite. No third container. A few dozen URLs pinged once a minute is trivial data volume.
- **ADR-4: APScheduler in-process vs external cron** → APScheduler. Shares the FastAPI process, no external dependencies.
- **ADR-5: Polling (10s fetch) vs WebSocket** → Polling. With 60s ping intervals, 10s polling is more than sufficient and dramatically simpler.
