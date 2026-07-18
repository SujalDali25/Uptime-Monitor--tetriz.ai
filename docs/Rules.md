# Rules

## What To Use
- Backend: FastAPI (only web framework AND static file server), httpx (only HTTP client), APScheduler (only scheduler), SQLAlchemy 2.0 async with aiosqlite (only ORM), Pydantic v2 (only validation), uvicorn (only ASGI server)
- Frontend: Vanilla HTML5, Vanilla CSS3 (no preprocessors, no frameworks), Vanilla JavaScript ES6+ (no frameworks, no libraries, no TypeScript, no build tools). The /frontend folder contains ONLY .html, .css, and .js files.
- DevOps: Docker (only containerization), Docker Compose (only orchestration), Python 3.11-slim base image (only base image)

## What To Avoid
- ❌ React/Vue/Angular/Svelte — overkill for a table and a form
- ❌ TypeScript — adds compilation step, unnecessary for 1 JS file
- ❌ Vite/Webpack/Parcel/esbuild — no build step needed for vanilla JS
- ❌ Nginx/Caddy — FastAPI StaticFiles handles serving
- ❌ Node.js/npm/yarn — no JavaScript runtime or package manager needed
- ❌ package.json/node_modules — do not exist in this project, even inside /frontend
- ❌ Tailwind/Bootstrap/MUI — plain CSS, ~50 lines total
- ❌ External databases (PostgreSQL, MySQL, MongoDB, Redis) — SQLite only
- ❌ Message queues (RabbitMQ, Kafka, Celery) — APScheduler in-process
- ❌ WebSocket libraries — polling with fetch is sufficient
- ❌ State management (Redux, Zustand) — vanilla JS variables
- ❌ fetch wrapper libraries (axios, ky) — native fetch only
- ❌ CSS-in-JS/styled-components — plain .css file
- ❌ Authentication libraries — no auth
- ❌ Testing frameworks (pytest, jest) — not in scope
- ❌ Logging frameworks beyond Python's built-in logging
- ❌ Env var libraries (python-dotenv) — os.environ if needed
- ❌ API versioning (/api/v1/) — just /api/
- ❌ Pagination — return all results
- ❌ Class-based views — FastAPI router functions only
- ❌ Singleton/repository/DI patterns — SQLAlchemy directly
- ❌ Custom middleware — not needed
- ❌ FastAPI BackgroundTasks for pinging — APScheduler only
- ❌ Second Docker container — single container only
- ❌ CORS configuration — same origin, not needed

## Error Handling Rules
- Backend: wrap every ping in try/except, on httpx.ConnectError/TimeoutException/ConnectTimeout → status_code=0, is_up=False, response_time_ms=10000 (timeout value), log the error, continue to next URL. On unexpected exception: log, skip URL, continue. API returns 201 (create), 200 (get), 404 (not found), 422 (validation). Never 500 for expected failures.
- Frontend: wrap fetch calls in try/catch, show error text in UI on failure, don't crash the page, show "Unable to reach server" if backend is down, keep showing last known data if fetch fails

## AI Boundaries
- AI generates: all Python code, all HTML/CSS/JS, Dockerfile, docker-compose.yml
- AI does NOT decide: tech stack (single container is final), folder structure, seed URLs, ping interval (60s), polling interval (10s)
- Override AI if: suggests any ❌ item above, suggests adding node_modules or package.json to /frontend, suggests a second container, suggests React/TypeScript/Vite/Nginx, over-engineers with abstractions

## Code Style Rules
- Python: type hints on all functions, async/await for all I/O, thin router functions, one file per concern, snake_case functions, PascalCase classes
- JavaScript: ES6+ syntax (const/let, arrow functions, template literals, async/await, fetch), no var, no jQuery, camelCase functions and variables, single app.js file is fine for this scale
- CSS: single style.css file, dark background (#1a1a2e or similar), green (#22c55e) for UP, red (#ef4444) for DOWN, clean table layout, responsive enough for desktop
- HTML: semantic HTML5, single index.html, no framework templating
- Database tables: snake_case plural (urls, ping_results)
- API endpoints: snake_case
- Docker: service name lowercase (backend)
