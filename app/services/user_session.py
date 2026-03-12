"""User session service — all session state data access through this layer."""

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId

from app.db.mongodb import get_database
from app.models.schemas import UserSession, UserSessionCreate, UserSessionUpdate
from app.utils.errors import NotFoundError
from app.utils.logging import get_logger

logger = get_logger(__name__)

COLLECTION = "user_sessions"


class UserSessionService:
    """Service for user session CRUD and state updates. All DB access for sessions goes through here."""

    def __init__(self) -> None:
        self._db = get_database()

    def _coll(self):
        return self._db[COLLECTION]

    def create(self, payload: UserSessionCreate) -> UserSession:
        """Create a new session. session_id is generated if not provided."""
        now = datetime.now(timezone.utc)
        session_id = payload.session_id or str(ObjectId())
        doc: dict[str, Any] = {
            "session_id": session_id,
            "ability_score": 0.5,
            "questions_answered": [],
            "ability_history": [],
            "current_question": None,
            "completed": False,
            "started_at": now,
        }
        result = self._coll().insert_one(doc)
        doc["_id"] = result.inserted_id
        logger.info("user_session_created", id=str(result.inserted_id), session_id=session_id)
        return self._to_session(doc)

    def get_by_id(self, session_id: str) -> UserSession:
        """Fetch session by MongoDB _id. Raises NotFoundError if not found."""
        try:
            oid = ObjectId(session_id)
        except Exception:
            raise NotFoundError("Invalid session id", details={"session_id": session_id})
        doc = self._coll().find_one({"_id": oid})
        if not doc:
            raise NotFoundError("Session not found", details={"session_id": session_id})
        return self._to_session(doc)

    def get_by_session_id(self, session_id: str) -> UserSession | None:
        """Fetch session by external session_id. Returns None if not found."""
        doc = self._coll().find_one({"session_id": session_id})
        if not doc:
            return None
        return self._to_session(doc)

    def update(self, session_id: str, payload: UserSessionUpdate) -> UserSession:
        """Partially update session. Only provided fields are updated."""
        try:
            oid = ObjectId(session_id)
        except Exception:
            raise NotFoundError("Invalid session id", details={"session_id": session_id})
        update: dict[str, Any] = {}
        if payload.ability_score is not None:
            update["ability_score"] = payload.ability_score
        if payload.questions_answered is not None:
            update["questions_answered"] = payload.questions_answered
        if payload.ability_history is not None:
            update["ability_history"] = [entry.model_dump() for entry in payload.ability_history]
        if payload.current_question is not None:
            update["current_question"] = payload.current_question
        if payload.completed is not None:
            update["completed"] = payload.completed
        if not update:
            return self.get_by_id(session_id)
        result = self._coll().find_one_and_update(
            {"_id": oid},
            {"$set": update},
            return_document=True,
        )
        if not result:
            raise NotFoundError("Session not found", details={"session_id": session_id})
        logger.info("user_session_updated", session_id=session_id, fields=list(update.keys()))
        return self._to_session(result)

    @staticmethod
    def _to_session(doc: dict[str, Any]) -> UserSession:
        """Map DB document to UserSession model."""
        return UserSession(
            id=str(doc["_id"]),
            session_id=doc["session_id"],
            ability_score=doc.get("ability_score", 0.5),
            questions_answered=doc.get("questions_answered", []),
            ability_history=doc.get("ability_history", []),
            current_question=doc.get("current_question"),
            completed=doc.get("completed", False),
            started_at=doc["started_at"],
        )
