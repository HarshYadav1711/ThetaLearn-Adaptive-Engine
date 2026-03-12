"""Pydantic schemas for API request/response and validation."""

from datetime import datetime

from pydantic import BaseModel, Field, model_validator


# --- Common ---


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "ok"
    version: str = "0.1.0"


# --- Students (for adaptive testing) ---


class StudentCreate(BaseModel):
    """Payload to create a new student/session."""

    external_id: str | None = Field(default=None, description="External identifier for the student")


class StudentResponse(BaseModel):
    """Student or session representation in API responses."""

    id: str
    external_id: str | None = None
    created_at: datetime
    ability_estimate: float | None = None

    model_config = {"from_attributes": True}


# --- Questions ---


class QuestionBase(BaseModel):
    """Shared question fields for create and response."""

    question_text: str = Field(..., min_length=1)
    options: list[str] = Field(..., min_length=2)
    correct_answer: str = Field(...)
    difficulty: float = Field(..., ge=0.1, le=1.0, description="Difficulty from 0.1 (easiest) to 1.0 (hardest)")
    topic: str = Field(..., min_length=1)
    tags: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def correct_answer_in_options(self) -> "QuestionBase":
        if self.correct_answer not in self.options:
            raise ValueError("correct_answer must be one of the options")
        return self


class QuestionCreate(QuestionBase):
    """Payload to create a new question (no id or created_at)."""

    pass


class Question(QuestionBase):
    """Question as stored and returned from the database."""

    id: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- User sessions (adaptive testing session state) ---


class AbilityHistoryEntry(BaseModel):
    """Single step in ability progression within a session."""

    question_id: str
    ability_before: float
    ability_after: float
    difficulty: float
    correctness: bool


class UserSessionCreate(BaseModel):
    """Payload to create a new user session."""

    session_id: str | None = Field(default=None, description="Optional external session id; generated if omitted")


class UserSession(BaseModel):
    """User session state for adaptive testing."""

    id: str
    session_id: str
    ability_score: float = Field(default=0.5, ge=0.0, le=1.0)
    questions_answered: list[str] = Field(default_factory=list, description="Question ids in order answered")
    ability_history: list[AbilityHistoryEntry] = Field(
        default_factory=list,
        description="Timeline of ability updates for each answered question.",
    )
    current_question: str | None = Field(default=None, description="Current question id if in progress")
    completed: bool = Field(default=False)
    started_at: datetime

    model_config = {"from_attributes": True}


class UserSessionUpdate(BaseModel):
    """Partial update for user session (only provided fields)."""

    ability_score: float | None = Field(default=None, ge=0.0, le=1.0)
    questions_answered: list[str] | None = None
    ability_history: list[AbilityHistoryEntry] | None = None
    current_question: str | None = None
    completed: bool | None = None


# --- Adaptive engine API schemas ---


class StartSessionRequest(BaseModel):
    """Request body for starting a new adaptive session."""

    session_id: str | None = Field(
        default=None,
        description="Optional external session identifier. If omitted, one is generated.",
    )


class AdaptiveQuestionEnvelope(BaseModel):
    """Wrapper for a question returned by the adaptive engine."""

    question: Question | None
    completed: bool = Field(
        default=False,
        description="True if the session has no remaining questions.",
    )


class StartSessionResponse(AdaptiveQuestionEnvelope):
    """Response returned when starting a session."""

    session_id: str
    ability_score: float


class NextQuestionResponse(AdaptiveQuestionEnvelope):
    """Response returned when requesting the next question."""

    session_id: str
    ability_score: float


class SubmitAnswerRequest(BaseModel):
    """Payload for submitting an answer to a question."""

    session_id: str
    question_id: str
    selected_answer: str


class SubmitAnswerResponse(AdaptiveQuestionEnvelope):
    """Response after submitting an answer, including next question if any."""

    session_id: str
    correctness: bool
    ability_score: float


# --- Legacy / engine (item bank for 1D adaptive testing) ---


class QuestionItem(BaseModel):
    """Single question as used by the adaptive engine (e.g. logit scale)."""

    id: str
    difficulty: float = Field(..., ge=-5.0, le=5.0, description="Item difficulty (e.g. logit scale)")
    discrimination: float = Field(default=1.0, ge=0.01, le=5.0)
    content_ref: str | None = Field(default=None, description="Reference to question content/code")

    model_config = {"from_attributes": True}


class QuestionBankItem(QuestionItem):
    """Question as stored or returned from the question bank (e.g. with metadata)."""

    created_at: datetime | None = None
