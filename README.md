# ThetaLearn Adaptive Engine

AI-driven 1D adaptive testing prototype. Questions are selected dynamically based on a student's estimated ability.

## Tech stack

- **Python** 3.11+
- **FastAPI** — API layer
- **MongoDB** — persistence (pymongo)
- **Pydantic** — validation and settings

## Project structure

```
app/
  api/          # HTTP endpoints and route handlers
  core/         # Config, app bootstrap
  services/     # Business logic
  models/       # Pydantic and domain models
  db/           # MongoDB connection and data access
  utils/        # Logging, errors, helpers
```

## Setup

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and set values (e.g. `MONGODB_URI`).

3. Run the API:

   ```bash
   uvicorn app.main:app --reload
   ```

## Environment variables

See `.env.example` for required variables (`MONGODB_URI`, `MONGODB_DB_NAME`, etc.).

## Seeding the question bank

With MongoDB running, seed GRE-style questions (Algebra, Geometry, Vocabulary, Logical reasoning):

```bash
python -m db.seed_questions
```

## API

- **Health**: `GET /health` — liveness/readiness.
- **Students**: `POST /api/v1/students`, `GET /api/v1/students/{id}`.
- **Questions**: `GET /api/v1/questions`, `GET /api/v1/questions?topic=Algebra`, `GET /api/v1/questions/{id}`.
- **Sessions**: `POST /api/v1/sessions`, `GET /api/v1/sessions/{id}`, `PATCH /api/v1/sessions/{id}`.

## License

Proprietary.
