# AI Collaboration Log

## AI Tech Stack

| Phase | AI Model | Task |
|-------|----------|------|
| 1 — Planning | Gemini 3.1 Pro (High) | Generated all 5 planning documents (PRD, Architecture, Rules, Phases, Memory) |
| 2 — DB Models | Gemini 3.1 Pro (High) | Created database.py, models.py, schemas.py, requirements.txt |
| 3 — API Endpoints | Claude Sonnet 4.6 (Thinking) | Created routers/urls.py, main.py, seed.py. Fixed import paths. |
| 4 — Pinger Service | Claude Sonnet 4.6 (Thinking) | Created services/pinger.py with APScheduler + httpx |
| 5 — Frontend | Gemini 3.5 Flash (High) | Created index.html, style.css, app.js — dark theme dashboard |
| 6 — Docker | Claude Sonnet 4.6 (Thinking) | Created Dockerfile, docker-compose.yml, .dockerignore, .gitignore |
| 7 — E2E Verification | Claude Opus 4.6 (Thinking) | Ran docker compose, browser-tested all features, zero bugs found |
| 8 — Documentation | Claude Opus 4.6 (Thinking) | Created README.md and this AI_LOG.md |

## Prompts That Shipped It

### Planning Phase (Phase 1)
The user provided a comprehensive 400+ line prompt specifying:
- Exact file structure and content requirements for 5 planning documents
- Non-negotiable constraints (single container, no React/TypeScript/Nginx/npm)
- 8-phase execution plan with explicit stop-and-wait between each phase
- Architecture Decision Records (ADRs) pre-decided
- Detailed code style rules covering Python, JavaScript, CSS, HTML, and Docker

This single mega-prompt eliminated all ambiguity and prevented the AI from over-engineering.

### Backend (Phases 2-4)
No additional prompts needed — the planning documents were the prompt. The AI read docs/Phases.md for each phase's task list, docs/Rules.md for constraints, and docs/Architecture.md for the folder structure. The user simply typed "NEXT" between phases.

### Frontend (Phase 5)
Same approach — "NEXT" was the only prompt. The AI followed the specs in Phases.md (dark theme, green/red badges, 10s polling) and Rules.md (vanilla JS only, no frameworks).

### Docker (Phase 6)
"NEXT" again. The AI identified a path issue (FRONTEND_DIR) proactively and fixed it before creating the Dockerfile.

### Verification (Phase 7)
"NEXT" triggered E2E testing. Docker Desktop wasn't running initially — the AI detected the error, asked the user to start Docker, and retried successfully after "RETRY".

## Course Corrections

### 1. Import Path Bug (Phase 3)
- **What happened**: Phase 2 (Gemini 3.1 Pro) generated `models.py` with `from backend.database import Base`. This works when running from the project root, but breaks inside Docker where uvicorn runs from `/app/` (the backend directory contents, not a `backend/` package).
- **Bad code**: `from backend.database import Base`
- **Fix**: `from database import Base`
- **Caught by**: Claude Sonnet 4.6 during Phase 3, before any runtime error occurred.
- **Lesson**: Always consider the runtime working directory, not just the IDE's project structure.

### 2. Frontend Directory Path (Phase 6)
- **What happened**: Phase 3 set `FRONTEND_DIR = Path(__file__).parent.parent / "frontend"`. Inside Docker, `main.py` lives at `/app/main.py`, so `parent.parent` resolves to `/`, not the project root.
- **Bad code**: `FRONTEND_DIR = Path(__file__).parent.parent / "frontend"`
- **Fix**: `FRONTEND_DIR = Path(__file__).parent / "frontend"` — then the Dockerfile copies `frontend/` into `/app/frontend/`, making the path `/app/frontend` correct.
- **Caught by**: Claude Sonnet 4.6 during Phase 6, proactively reviewing main.py before writing the Dockerfile.
- **Lesson**: Docker WORKDIR changes all relative path assumptions. Always trace `Path(__file__)` through the actual container filesystem.

### 3. Docker Desktop Not Running (Phase 7)
- **What happened**: `docker compose up --build` failed with "open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified."
- **Fix**: User started Docker Desktop, then replied "RETRY".
- **Lesson**: Not a code issue — environmental prerequisite. The error message was clear enough to diagnose immediately.

### 4. Build Context Strategy (Phase 6)
- **What happened**: The original Phases.md spec said `build: ./backend` in docker-compose.yml. But the Dockerfile needs to `COPY frontend/` which lives outside `backend/`. Docker's `COPY` cannot reference `../`.
- **Fix**: Changed docker-compose.yml to `build: context: .` (project root) with `dockerfile: backend/Dockerfile`. This gives the Dockerfile access to both `backend/` and `frontend/` directories.
- **Caught by**: Claude Sonnet 4.6 during Phase 6.
- **Lesson**: When a Dockerfile needs files from sibling directories, the build context must be their common parent.

## What Worked Well

1. **Detailed upfront planning eliminated 90% of potential issues.** The user's mega-prompt pre-decided every technology choice, file structure, and API design. The AI never had to guess.
2. **Phase-by-phase execution with explicit approval** prevented runaway changes and kept the project reviewable.
3. **Switching AI models per phase** (Gemini for planning/frontend, Claude for backend/Docker) let each model play to its strengths.
4. **The single-container architecture** was the right call — zero CORS issues, zero Nginx config, zero Node.js build problems. The entire frontend is 3 files served by FastAPI's StaticFiles.
5. **Immediate first ping** (`next_run_time=now`) meant the dashboard showed real data within seconds of startup, not after a 60-second wait.
