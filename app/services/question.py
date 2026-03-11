"""Question bank service — all question data access through this layer."""

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId

from app.db.mongodb import get_database
from app.models.schemas import Question, QuestionCreate
from app.utils.errors import NotFoundError
from app.utils.logging import get_logger

logger = get_logger(__name__)

COLLECTION = "questions"


class QuestionService:
    """Service for question CRUD and queries. All DB access for questions goes through here."""

    def __init__(self) -> None:
        self._db = get_database()

    def _coll(self):
        return self._db[COLLECTION]

    def create(self, payload: QuestionCreate) -> Question:
        """Insert a single question. Returns the created question with id and created_at."""
        now = datetime.now(timezone.utc)
        doc = payload.model_dump()
        doc["created_at"] = now
        result = self._coll().insert_one(doc)
        doc["_id"] = result.inserted_id
        logger.info("question_created", question_id=str(result.inserted_id), topic=payload.topic)
        return self._to_question(doc)

    def get_by_id(self, question_id: str) -> Question:
        """Fetch a question by ID. Raises NotFoundError if not found."""
        try:
            oid = ObjectId(question_id)
        except Exception:
            raise NotFoundError("Invalid question id", details={"question_id": question_id})
        doc = self._coll().find_one({"_id": oid})
        if not doc:
            raise NotFoundError("Question not found", details={"question_id": question_id})
        return self._to_question(doc)

    def list_by_topic(self, topic: str, limit: int = 100) -> list[Question]:
        """Return questions for a topic, most recent first."""
        cursor = self._coll().find({"topic": topic}).sort("created_at", -1).limit(limit)
        return [self._to_question(d) for d in cursor]

    def list_by_difficulty(self, min_difficulty: float, max_difficulty: float, limit: int = 100) -> list[Question]:
        """Return questions in a difficulty range."""
        cursor = (
            self._coll()
            .find({"difficulty": {"$gte": min_difficulty, "$lte": max_difficulty}})
            .sort("created_at", -1)
            .limit(limit)
        )
        return [self._to_question(d) for d in cursor]

    def list_all(self, limit: int = 500) -> list[Question]:
        """Return all questions, most recent first. Used for seeding checks and admin."""
        cursor = self._coll().find({}).sort("created_at", -1).limit(limit)
        return [self._to_question(d) for d in cursor]

    def insert_many(self, payloads: list[QuestionCreate]) -> list[Question]:
        """Bulk insert questions. Used by seeding. Returns created questions."""
        if not payloads:
            return []
        now = datetime.now(timezone.utc)
        docs = [p.model_dump() for p in payloads]
        for d in docs:
            d["created_at"] = now
        result = self._coll().insert_many(docs)
        logger.info("questions_inserted", count=len(result.inserted_ids))
        inserted = list(self._coll().find({"_id": {"$in": result.inserted_ids}}))
        return [self._to_question(d) for d in inserted]

    @staticmethod
    def _to_question(doc: dict[str, Any]) -> Question:
        """Map DB document to Question model."""
        return Question(
            id=str(doc["_id"]),
            question_text=doc["question_text"],
            options=doc["options"],
            correct_answer=doc["correct_answer"],
            difficulty=doc["difficulty"],
            topic=doc["topic"],
            tags=doc.get("tags", []),
            created_at=doc["created_at"],
        )
