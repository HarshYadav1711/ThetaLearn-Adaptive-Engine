"""Pydantic schemas for API request/response and validation."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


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
    # Ability estimate placeholder for adaptive engine (not implemented yet)
    ability_estimate: float | None = None

    model_config = {"from_attributes": True}


# --- Questions (item bank for 1D adaptive testing) ---


class QuestionItem(BaseModel):
    """Single question as used by the adaptive engine."""

    id: str
    difficulty: float = Field(..., ge=-5.0, le=5.0, description="Item difficulty (e.g. logit scale)")
    discrimination: float = Field(default=1.0, ge=0.01, le=5.0)
    content_ref: str | None = Field(default=None, description="Reference to question content/code")

    model_config = {"from_attributes": True}


class QuestionBankItem(QuestionItem):
    """Question as stored or returned from the question bank (e.g. with metadata)."""

    created_at: datetime | None = None
