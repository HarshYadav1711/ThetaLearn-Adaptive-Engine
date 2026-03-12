## Project Overview

ThetaLearn Adaptive Engine is a backend service for AI-driven diagnostic and practice testing.  
It runs a 1D adaptive testing loop that estimates a student's ability in real time and selects GRE‑style questions whose difficulty is best matched to that ability. The system can also generate short, targeted study plans based on a learner’s weaknesses.

Tech stack:
- **Python** 3.11+
- **FastAPI** — HTTP API surface
- **MongoDB** (via `pymongo`) — question bank and session state
- **Pydantic** — schemas and validation
- **Optional OpenAI** — AI-powered study plan generation

## System Architecture

- **FastAPI API layer (`app/api`)**  
  Exposes REST endpoints for health checks, students, questions, sessions, adaptive testing, and study plans. Each router is thin and delegates to service classes.

- **Adaptive engine (`app/core/adaptive_engine.py`)**  
  Implements a simplified Item Response Theory (IRT)-inspired algorithm. It maintains a scalar ability score θ in \[0.1, 1.0\], updates θ after every answer, and selects the next question whose difficulty is closest to θ.

- **MongoDB data layer (`app/db`, `app/services/question.py`, `app/services/user_session.py`)**  
  Stores:
  - Question bank (text, options, correct answer, difficulty, topic, tags).
  - User sessions (session id, ability score, questions already answered, current question, completion flag).
  All persistence access goes through service classes for clean separation.

- **AI insights module (`app/services/study_plan_service.py`)**  
  Generates 3‑step study plans from ability, missed topics, and difficulty reached.  
  - By default uses a heuristic, rule-based provider (no external calls).  
  - If `OPENAI_API_KEY` is configured and the `openai` package is installed, it can switch to an OpenAI‑compatible provider that calls chat completions.

### High-level data flow

```text
Client (web / app)
        |
        v
FastAPI backend (app.main / app.api)
        |
        v
Adaptive engine (ability update + question selection)
        |
        v
MongoDB question bank & session store
        |
        v
AI study plan generator (heuristic or OpenAI-backed)
```

1. The **client** calls FastAPI endpoints to start sessions, fetch questions, and submit answers.
2. The **FastAPI backend** uses services to update session state and delegate to the adaptive engine.
3. The **adaptive engine** reads the current ability, selects the next question based on difficulty, and updates ability after each response.
4. The **MongoDB layer** persists questions, sessions, and ability history so progress can be analyzed later.
5. The **AI study plan generator** consumes ability scores, mistakes, and difficulty reached to produce a 3‑step follow‑up study plan.

## Adaptive Algorithm

- **Ability estimation**
  - Each session has an ability score θ in \[0.1, 1.0\]; new sessions start at **θ = 0.5**.
  - After each answer, θ is updated by a small step that depends on:
    - Whether the answer was correct.
    - The distance between θ and the question’s difficulty.
  - Correct answers move θ toward the item’s difficulty (slightly more if the item is harder than θ).  
    Incorrect answers move θ downward (penalizing missed easy questions more strongly).  
  - Ability is always clamped to the valid range \[0.1, 1.0\].

- **Question selection**
  - The engine considers all questions in the bank that have **not** yet been administered in the session.
  - It chooses the question whose `difficulty` is **closest to current θ**.  
  - If no unseen questions remain, the session is marked as completed and no further question is returned.

This yields a simple, explainable form of computerized adaptive testing: as the learner answers correctly, questions become harder; if they struggle, the engine backs off toward easier items.

## Running the Project

1. **Create and activate a virtual environment**

   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**

   Copy `.env.example` to `.env` and edit as needed:

   ```bash
   copy .env.example .env   # Windows
   ```

   Key settings:
   - `MONGODB_URI` — e.g. `mongodb://localhost:27017`
   - `MONGODB_DB_NAME` — e.g. `theta_learn`
   - Optional: `OPENAI_API_KEY` for LLM‑backed study plans

4. **Seed the question bank**

   Ensure MongoDB is running, then:

   ```bash
   python -m db.seed_questions
   ```

   This loads 20+ GRE‑style questions spanning Algebra, Geometry, Vocabulary, and Logical reasoning.

5. **Run the server**

   ```bash
   uvicorn app.main:app --reload
   ```

   - Swagger UI: `http://localhost:8000/docs`  
   - ReDoc: `http://localhost:8000/redoc`

## API Endpoints

Base path: `/api/v1` unless noted otherwise.

- **Health**
  - `GET /health` — liveness/readiness probe.

- **Students**
  - `POST /api/v1/students` — create a student record.
  - `GET /api/v1/students/{id}` — fetch a student by id.

- **Questions**
  - `GET /api/v1/questions` — list questions (optionally filtered):
    - Query params: `topic`, `min_difficulty`, `max_difficulty`, `limit`.
  - `GET /api/v1/questions/{id}` — fetch a specific question.

- **Sessions (generic)**
  - `POST /api/v1/sessions` — create a raw session (without adaptive flow).
  - `GET /api/v1/sessions/{id}` — get session state.
  - `PATCH /api/v1/sessions/{id}` — partially update session fields.

- **Adaptive testing workflow**
  - `POST /api/v1/start-session`  
    - Body: `{ "session_id"?: string }` (optional external id).  
    - Creates an adaptive session, initializes θ = 0.5, selects the first question, and returns:
      - `session_id`, `ability_score`, `question`, `completed`.
  - `GET /api/v1/next-question/{session_id}`  
    - Returns the next adaptive question for the session:
      - `session_id`, `ability_score`, `question`, `completed`.
  - `POST /api/v1/submit-answer`  
    - Body: `{ "session_id": string, "question_id": string, "selected_answer": string }`.  
    - Validates that the question belongs to this session and was not already answered.  
    - Updates ability, appends the question to `questions_answered`, selects the next question, and returns:
      - `session_id`, `correctness`, `ability_score`, `question`, `completed`.

All endpoints use Pydantic models for request/response validation and a shared `AppError` handler for structured JSON errors.

## AI Usage Log

AI tools were used to accelerate:
- **Architecture scaffolding**: generating an initial FastAPI project layout, configuration, logging setup, and database layer with clean separation of concerns.
- **Adaptive engine design**: drafting and iterating on the IRT‑inspired ability update heuristic and question selection strategy, while keeping the code readable and explainable.
- **Content seeding and study plans**: producing realistic GRE‑style questions and a heuristic study‑plan generator, plus an optional OpenAI integration for richer study recommendations.

All AI‑generated code and content were reviewed and adjusted for clarity, safety, and alignment with production backend practices.
