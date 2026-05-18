# Travel Planner API

A RESTful CRUD API built with **Django** and **Django REST Framework (DRF)**. Travelers can plan trips, attach places from the [Art Institute of Chicago API](https://api.artic.edu/docs/), and manage notes for each location.

## Features

- **Project management** — create, update, list, and delete travel projects
- **Third-party integration** — validates places via the Art Institute of Chicago API (`GET /api/v1/artworks/{id}`)
- **Basic authentication** — all API endpoints require a valid user (HTTP Basic or session login in browsable API)
- **Pagination & filtering** — list endpoints support `page`, filters, search, and ordering
- **External API caching** — Art Institute validation responses are cached (default: 1 hour)
- **Docker** — `Dockerfile` + `docker-compose.yml` for running on another machine
- **Business rules**
  - Marks a project as `is_completed` when all its places are visited
  - Blocks project deletion if any place is marked as visited
  - Enforces 1–10 places per project on create-with-places
  - Prevents duplicate `external_id` values within the same project

## Tech Stack

| Component | Choice |
|-----------|--------|
| Language | Python 3.12+ |
| Framework | Django 4.2 LTS |
| API | Django REST Framework |
| Filtering | django-filter |
| Database | SQLite |
| Package manager | [uv](https://github.com/astral-sh/uv) |

---

## Getting Started

### Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv)

### Local development

1. **Clone the repository**

   ```bash
   git clone https://github.com/ParanoyaFobios/test_task_crewred.git
   cd test_task_CrewRed
   ```

2. **Install dependencies** (creates `.venv` from `uv.lock`)

   ```bash
   uv sync
   ```

3. **Run Django commands** — either activate the venv **or** use `uv run` (no activation needed):

   **Option A — activate virtual environment**

   - **Linux / macOS:** `source .venv/bin/activate`
   - **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

   **Option B — `uv run` (recommended, same as locked env)**

   ```bash
   uv run python manage.py migrate
   uv run python manage.py createsuperuser
   uv run python manage.py runserver
   ```

The API is available at: **http://127.0.0.1:8000/api/**

---

## Docker

For the bonus requirement, the project includes:

- **`Dockerfile`** — copies `uv` from the official image, runs `uv sync --locked` (same lockfile as local dev), puts `.venv/bin` on `PATH`
- **`docker-compose.yml`** — one-command startup with persisted SQLite data

You do **not** need Python or uv installed on the host — only Docker.

```bash
docker compose up --build
```

Inside the image, dependencies are installed with **uv** (not `pip install`). Migrations and the default API user are created by `entrypoint.sh` before the server starts.

Default credentials (change in `docker-compose.yml` for real use):

| Variable | Default |
|----------|---------|
| `DJANGO_SUPERUSER_USERNAME` | `traveler` |
| `DJANGO_SUPERUSER_PASSWORD` | `traveler` |

API: **http://127.0.0.1:8000/api/**

---

## Authentication

All `/api/` endpoints require authentication (`IsAuthenticated`).

### HTTP Basic (curl, Postman)

```bash
curl -u traveler:traveler http://127.0.0.1:8000/api/projects/
```

### Browsable API

Open **http://127.0.0.1:8000/api/projects/** and log in with the same username/password (session auth).

---

## Pagination

List responses are paginated:

| Query param | Description |
|-------------|-------------|
| `page` | Page number (default: 1) |
| `page_size` | Items per page (default: 10, max: 100) |

Example:

```http
GET /api/projects/?page=2&page_size=5
```

Response shape:

```json
{
  "count": 25,
  "next": "http://127.0.0.1:8000/api/projects/?page=3&page_size=5",
  "previous": "http://127.0.0.1:8000/api/projects/?page=1&page_size=5",
  "results": []
}
```

Nested place lists (`GET /api/projects/{id}/places/`) use the same pagination format.

---

## Filtering & search

### Projects (`GET /api/projects/`)

| Query param | Description |
|-------------|-------------|
| `is_completed` | `true` / `false` |
| `name` | Case-insensitive substring match |
| `start_date_after` | ISO date (inclusive) |
| `start_date_before` | ISO date (inclusive) |
| `search` | Search in `name` and `description` |
| `ordering` | e.g. `-created_at`, `start_date`, `name` |

Example:

```http
GET /api/projects/?is_completed=false&search=Chicago&ordering=-start_date
```

### Places in a project (`GET /api/projects/{id}/places/`)

| Query param | Description |
|-------------|-------------|
| `is_visited` | `true` / `false` |
| `external_id` | Exact Art Institute artwork ID |
| `page`, `page_size` | Pagination |

Example:

```http
GET /api/projects/1/places/?is_visited=false&page=1
```

---

## API Endpoints

Base URL: `/api/` — all routes require authentication.

### Travel projects

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/projects/` | List travel projects (paginated, filterable) |
| `POST` | `/api/projects/` | Create a project with nested `places` (min 1, max 10) |
| `GET` | `/api/projects/{id}/` | Get a single project (includes nested places) |
| `PUT` / `PATCH` | `/api/projects/{id}/` | Update name, description, start date |
| `DELETE` | `/api/projects/{id}/` | Delete project (fails if any place is visited) |

### Project places

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/projects/{id}/places/` | List places (paginated, filterable) |
| `POST` | `/api/projects/{id}/places/` | Add a place (validated against Art Institute API) |
| `GET` | `/api/projects/{id}/places/{place_id}/` | Get a single place (`place_id` = internal DB id) |
| `PUT` / `PATCH` | `/api/projects/{id}/places/{place_id}/` | Update `notes` and/or `is_visited` |

> **`place_id`** is the internal primary key of `ProjectPlace`, not the Art Institute `external_id`.

---

## Request / Response Examples

### Create a project with nested places

```http
POST /api/projects/
Authorization: Basic ...
Content-Type: application/json
```

```json
{
  "name": "Trip to Chicago Museums",
  "description": "Exploring famous artwork targets.",
  "start_date": "2026-06-15",
  "places": [
    { "external_id": "12969" },
    { "external_id": "27" }
  ]
}
```

### Add a place to an existing project

```http
POST /api/projects/1/places/
Authorization: Basic ...
Content-Type: application/json
```

```json
{
  "external_id": "4",
  "notes": "Must see this painting in the morning!"
}
```

If `external_id` does not exist in the Art Institute API, the API returns **400 Bad Request**.

### Update place status (may auto-complete the project)

```http
PATCH /api/projects/1/places/2/
Authorization: Basic ...
Content-Type: application/json
```

```json
{
  "is_visited": true,
  "notes": "Visited! Absolutely breathtaking architecture."
}
```

When every place in the project has `is_visited: true`, the project’s `is_completed` field is set to `true`.

---

## External API & caching

Places are validated with:

```text
GET https://api.artic.edu/api/v1/artworks/{external_id}
```

Successful validation results are cached in memory (LocMem) for `ARTIC_API_CACHE_TIMEOUT` seconds (default: **3600**). Set via environment variable in Docker or `settings.py` locally.

Example artwork IDs: `12969`, `27`, `4`.

---

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DJANGO_SECRET_KEY` | (dev key in settings) | Django secret key |
| `DJANGO_DEBUG` | `1` | `1` = debug on |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated hosts |
| `DATABASE_PATH` | `./db.sqlite3` | SQLite file path |
| `ARTIC_API_CACHE_TIMEOUT` | `3600` | Cache TTL for Art Institute checks (seconds) |
| `DJANGO_SUPERUSER_USERNAME` | — | Auto-created user (Docker entrypoint) |
| `DJANGO_SUPERUSER_PASSWORD` | — | Password for auto-created user |
| `DJANGO_SUPERUSER_EMAIL` | `api@example.com` | Email for auto-created user |

---

## Project Structure

```text
test_task_CrewRed/
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh
├── manage.py
├── pyproject.toml
├── traveler/              # Django project settings & root URLs
└── trips/                 # App: models, serializers, views, services
    ├── filters.py
    ├── pagination.py
    ├── models.py
    ├── serializers.py
    ├── views.py
    ├── services.py        # Art Institute API client + cache
    └── urls.py
```

---

## License

Test assessment project — use as required by the hiring process.
