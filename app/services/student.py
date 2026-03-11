"""Student/session service for adaptive testing (minimal CRUD placeholder)."""

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId

from app.db.mongodb import get_database
from app.models.schemas import StudentCreate, StudentResponse
from app.utils.errors import NotFoundError
from app.utils.logging import get_logger

logger = get_logger(__name__)

COLLECTION = "students"


class StudentService:
    """Service for student/session operations. Used by adaptive engine for ability tracking."""

    def __init__(self) -> None:
        self._db = get_database()

    def _coll(self):
        return self._db[COLLECTION]

    def create(self, payload: StudentCreate) -> StudentResponse:
        """Create a new student/session. Returns the created student."""
        now = datetime.now(timezone.utc)
        doc: dict[str, Any] = {
            "external_id": payload.external_id,
            "created_at": now,
            "ability_estimate": None,
        }
        result = self._coll().insert_one(doc)
        doc["_id"] = result.inserted_id
        logger.info("student_created", student_id=str(result.inserted_id))
        return self._to_response(doc)

    def get(self, student_id: str) -> StudentResponse:
        """Fetch a student by ID. Raises NotFoundError if not found."""
        try:
            oid = ObjectId(student_id)
        except Exception:
            raise NotFoundError("Invalid student id", details={"student_id": student_id})
        doc = self._coll().find_one({"_id": oid})
        if not doc:
            raise NotFoundError("Student not found", details={"student_id": student_id})
        return self._to_response(doc)

    @staticmethod
    def _to_response(doc: dict[str, Any]) -> StudentResponse:
        """Map DB document to StudentResponse."""
        return StudentResponse(
            id=str(doc["_id"]),
            external_id=doc.get("external_id"),
            created_at=doc["created_at"],
            ability_estimate=doc.get("ability_estimate"),
        )
