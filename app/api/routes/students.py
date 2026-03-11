"""Student/session endpoints for adaptive testing."""

from fastapi import APIRouter, Depends

from app.api.deps import get_student_service
from app.models.schemas import StudentCreate, StudentResponse
from app.services.student import StudentService

router = APIRouter()


@router.post("", response_model=StudentResponse, status_code=201)
def create_student(
    payload: StudentCreate,
    service: StudentService = Depends(get_student_service),
) -> StudentResponse:
    """Create a new student/session for adaptive testing."""
    return service.create(payload)


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: str,
    service: StudentService = Depends(get_student_service),
) -> StudentResponse:
    """Get a student by ID."""
    return service.get(student_id)
