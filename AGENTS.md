# AGENTS.md

Guidelines for AI agents working in this repository (`applifting-agentic` — Weather Dashboard).

## Project Structure & Commands

- **`backend/`** — Python 3.12+, FastAPI, SQLite, managed with `uv`:
  - Run dev server: `uv run uvicorn weather_api.main:app --reload`
  - Run tests: `uv run pytest`
- **`frontend/`** — React 19, TypeScript, Vite, Tailwind CSS v4, managed with `pnpm`:
  - Run dev server: `pnpm dev` (proxies `/api` to `http://localhost:8000`)
  - Typecheck & build: `pnpm build` (`tsc -b && vite build`)
  - Lint: `pnpm lint`

## Architecture & Separation of Concerns

- **Backend layers**: Keep HTTP routing, business logic, data access, and schemas separated (`routers/`, `services/`, `repositories/`, `schemas/`, `config.py`, `db.py`). Prefix API routes with `/api`.
- **Database lifecycle**: Use FastAPI `Depends` and context managers for DB connections. Do not open global connections or run migrations/seeds at module import time.
- **Frontend ↔ Backend boundary**: Frontend must talk **only** to our backend via `/api`—never call OpenWeatherMap directly from the browser.
- **Frontend layers**: Keep API calls (`src/api/`), types/validation (`src/types/`), data hooks, and presentational components separate.
- **Consistent API contract**: Use `camelCase` consistently across all JSON API request/response payloads and frontend types.

## Security & Validation (Non-Negotiable)

- **No SQL Injection**: Always use parameterized SQL queries (`?`). Never build SQL with string concatenation or `%` formatting.
- **No hardcoded secrets**: Load `OPEN_WEATHER_API_KEY`, `ADMIN_TOKEN`, `DB_PATH`, and `CORS_ORIGINS` from environment variables. Never expose API keys in frontend code, `/health`, or logs.
- **Transport & Auth**: Use `https://` for upstream requests, keep `debug=False` outside local dev, restrict CORS origins, and pass admin tokens in `Authorization: Bearer <token>` (verified with `secrets.compare_digest`), returning `401`/`403` on failure.
- **Upstream & Cache safety**: Always set explicit `timeout` and check status (`raise_for_status()`) on HTTP calls. Key weather cache by `(city, units)` with a TTL, and never cache error responses. Return proper HTTP status codes (`400`, `401`, `404`, `502`), never `200` with `{"error": ...}`.

## Frontend Reliability & Accessibility

- Handle `loading`, `error`, and empty states explicitly in UI (no silent `return null` on errors). Check `res.ok`, use `AbortController` in `useEffect`, and wrap the app in an Error Boundary.
- Use semantic HTML (`<main>`, `<article>`, `<h1>`/`<h2>`), descriptive `alt` attributes on images, `aria-hidden="true"` on decorative icons, and a meaningful document `<title>`.
- Remove debug logs (`console.log`, `print` with URLs) and dead/commented-out code.

## Working Style

- Work in small, clean, reviewable steps suited for a 45-minute live-coding refactor—prioritize correctness, clarity, and maintainability over over-engineering.
- Verify changes with `uv run pytest`, `pnpm build`, and `pnpm lint` after edits, and only report checks/behaviors you directly observed.
