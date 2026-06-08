# CLAUDE.md

Context for AI agents working in this repo.

## What this is

A minimal FastAPI REST service for TODO tasks, backed by a local SQLite file (`todo.db` in the repo root, gitignored).

## Stack

- Python 3.12
- FastAPI + Uvicorn
- Pydantic v2
- Stdlib `sqlite3` (raw SQL — **no ORM**, do not introduce SQLAlchemy or similar)

## Layout

```
app/
  main.py       # FastAPI app + lifespan that calls init_db()
  database.py   # sqlite3 connection helper, runs migrations
  routes.py     # /tasks endpoints, all raw SQL
  schemas.py    # Pydantic models (TaskCreate, Task)
migrations/
  initial.sql   # schema, runs only on first-time setup
  seed.sql      # sample tasks, runs only on first-time setup
Makefile        # setup, dev
requirements.txt
todo.db         # auto-created on first run, gitignored
```

## Database

- Single table `tasks(id, title, description, completed, created_at)`.
- `completed` stored as INTEGER (0/1), converted to bool at the Pydantic boundary.
- `created_at` defaulted by SQLite via `datetime('now')` (UTC, no tz suffix).
- All access goes through `app.database.connection()` — a context manager that commits on success, rolls back on exception, always closes.
- Schema lives in `migrations/initial.sql`; sample rows in `migrations/seed.sql`. Applied by `init_db()` from the FastAPI lifespan, but only when the `tasks` table does not yet exist (checked via `sqlite_master`). On every subsequent startup, `init_db()` is a no-op. To re-seed, delete `todo.db`. No migration tooling — files are run via `sqlite3.Connection.executescript`. Adding more migrations later would need a `schema_migrations` tracking table.

## Conventions

- No ORM. Use parameterized SQL (`?` placeholders) — never string-interpolate user input.
- Return Pydantic `Task` from handlers; convert `sqlite3.Row` via `_row_to_task` in `routes.py`.
- 404 via `HTTPException` when a task id doesn't exist; check before update/delete using `_fetch_task`.
- No pre-commit, no linter/formatter wired up. Keep the surface minimal.

## Commands

- `make setup` — create `.venv/`, install requirements.
- `make dev` — run uvicorn with `--reload` on port 8000.
- `make test` — run pytest against `tests/`.

## Tests

- Live in `tests/`. Currently cover `GET /v1/tasks` only.
- `tests/conftest.py` provides a `client` fixture: monkeypatches `app.database.DB_PATH` to a per-test temp file, then enters `TestClient(app)` so the FastAPI lifespan runs `init_db()` against the fresh DB and seeds it.
- Adding new test modules: rely on the `client` fixture for an isolated DB per test. Don't import `app.main` before the monkeypatch — the fixture handles ordering.

## Endpoints

All task endpoints are mounted under `/v1`. `/health` stays at the root (unversioned, for infra checks).

| Method | Path                             |
|--------|----------------------------------|
| GET    | `/v1/tasks?completed=...`        |
| POST   | `/v1/tasks`                      |
| POST   | `/v1/tasks/{id}/complete`        |
| POST   | `/v1/tasks/{id}/incomplete`      |
| DELETE | `/v1/tasks/{id}`                 |
| GET    | `/health`                        |
