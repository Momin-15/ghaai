# GhaAi — Weed Record Manager

UCP BSSE final year project: AI weed detection for Pakistani crops.
This repo holds the **Version 1.0 "Weed Record Manager"** app (10 stories,
FYP-21..FYP-30) and the **Sprint 3 re-engineering changes** (FYP-31..FYP-34)
from the SREE Phase 2 report.

## Stack

- **Backend:** FastAPI + MongoDB (falls back to an in-memory `mongomock`
  database automatically when no `MONGO_URI` is set, so it runs with zero
  external services for grading/demo purposes).
- **Frontend:** a small dependency-free React page (`frontend/index.html`,
  React/Babel vendored under `frontend/vendor/` so it also works offline)
  used to produce the screenshots in the report.

## Running it locally

```bash
cd backend
python -m venv venv
source venv/bin/activate   # venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API comes up on `http://127.0.0.1:8000` (docs at `/docs`). With no
`MONGO_URI` set, it uses an in-memory database — restarting the server
clears the data, which is fine for demos and grading.

In a second terminal:

```bash
cd frontend
python -m http.server 5500
```

Open `http://127.0.0.1:5500` and register an account.

## Tests

```bash
cd backend
pytest
```

## Stories → code

| Key | Story | Where |
|---|---|---|
| FYP-21 | Register/login (JWT) | `app/routers/auth.py` |
| FYP-22 | Field CRUD | `app/routers/fields.py` |
| FYP-23 | Photo upload | `app/routers/photos.py` |
| FYP-24 | Photo gallery | `app/routers/photos.py` |
| FYP-25 | Record observation | `app/routers/observations.py` |
| FYP-26 | Weed catalogue | `app/routers/catalogue.py` |
| FYP-27 | Search/filter observations | `app/routers/observations.py` |
| FYP-28 | Treatment logging | `app/routers/treatments.py` |
| FYP-29 | Dashboard | `app/routers/dashboard.py` |
| FYP-30 | CSV/PDF export | `app/routers/export.py` |
| FYP-34 | Tests before changing upload/observation code | `backend/tests/` |
| FYP-33 | AI provider adapter class | `app/services/ai_provider.py` |
| FYP-31 | AI weed identification | `app/routers/identify.py` |
| FYP-32 | Pagination of observations | `app/routers/observations.py` |

Jira project: https://gfxmakers1.atlassian.net/browse/FYP
