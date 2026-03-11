"""
Seed the question bank with GRE-style questions.

Run from project root:
    python -m db.seed_questions
    # or
    python db/seed_questions.py

Uses QuestionService so all writes go through the service layer.
"""

import sys
from pathlib import Path

# Ensure project root is on path when run as script
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from dotenv import load_dotenv

load_dotenv(_project_root / ".env")

from app.db.mongodb import connect_db, close_db
from app.models.schemas import QuestionCreate
from app.services.question import QuestionService


def build_seed_questions() -> list[QuestionCreate]:
    """Return at least 20 GRE-style questions across Algebra, Geometry, Vocabulary, Logical reasoning."""
    return [
        # --- Algebra (5) ---
        QuestionCreate(
            question_text="If 3x + 7 = 22, what is the value of x?",
            options=["3", "4", "5", "6", "7"],
            correct_answer="5",
            difficulty=0.3,
            topic="Algebra",
            tags=["linear", "equation"],
        ),
        QuestionCreate(
            question_text="For what value of k does the equation x² - 4x + k = 0 have exactly one real solution?",
            options=["0", "2", "4", "8", "16"],
            correct_answer="4",
            difficulty=0.6,
            topic="Algebra",
            tags=["quadratic", "discriminant"],
        ),
        QuestionCreate(
            question_text="If 2^a = 8 and 3^b = 81, what is a + b?",
            options=["5", "6", "7", "8", "9"],
            correct_answer="7",
            difficulty=0.5,
            topic="Algebra",
            tags=["exponents"],
        ),
        QuestionCreate(
            question_text="The sum of two numbers is 24 and their product is 135. What is the larger number?",
            options=["9", "12", "15", "18", "21"],
            correct_answer="15",
            difficulty=0.7,
            topic="Algebra",
            tags=["quadratic", "word problem"],
        ),
        QuestionCreate(
            question_text="If f(x) = x² - 2x + 1, what is f(3) - f(2)?",
            options=["0", "1", "2", "3", "4"],
            correct_answer="2",
            difficulty=0.4,
            topic="Algebra",
            tags=["function", "evaluation"],
        ),
        # --- Geometry (5) ---
        QuestionCreate(
            question_text="In a right triangle with legs of length 3 and 4, what is the length of the hypotenuse?",
            options=["4", "5", "6", "7", "12"],
            correct_answer="5",
            difficulty=0.25,
            topic="Geometry",
            tags=["pythagorean", "right triangle"],
        ),
        QuestionCreate(
            question_text="The radius of a circle is increased by 50%. By what percent does its area increase?",
            options=["50%", "75%", "100%", "125%", "150%"],
            correct_answer="125%",
            difficulty=0.55,
            topic="Geometry",
            tags=["circle", "area", "percent"],
        ),
        QuestionCreate(
            question_text="Two parallel lines are cut by a transversal. If one of the alternate interior angles measures 72°, what does the other measure?",
            options=["18°", "72°", "90°", "108°", "288°"],
            correct_answer="72°",
            difficulty=0.5,
            topic="Geometry",
            tags=["parallel lines", "angles"],
        ),
        QuestionCreate(
            question_text="A cube has volume 64. What is the length of a space diagonal from one vertex to the opposite vertex?",
            options=["4", "4√2", "4√3", "8", "8√2"],
            correct_answer="4√3",
            difficulty=0.75,
            topic="Geometry",
            tags=["cube", "diagonal", "3d"],
        ),
        QuestionCreate(
            question_text="In a triangle with sides 7, 24, and 25, what is the area?",
            options=["84", "168", "175", "336", "420"],
            correct_answer="84",
            difficulty=0.6,
            topic="Geometry",
            tags=["triangle", "area", "pythagorean triple"],
        ),
        # --- Vocabulary (6) ---
        QuestionCreate(
            question_text="Which word is most similar in meaning to PROFUSE?",
            options=["scarce", "abundant", "reluctant", "vague", "hasty"],
            correct_answer="abundant",
            difficulty=0.4,
            topic="Vocabulary",
            tags=["synonym"],
        ),
        QuestionCreate(
            question_text="Which word is most opposite in meaning to EBULLIENT?",
            options=["cheerful", "melancholic", "energetic", "optimistic", "enthusiastic"],
            correct_answer="melancholic",
            difficulty=0.55,
            topic="Vocabulary",
            tags=["antonym"],
        ),
        QuestionCreate(
            question_text="LACONIC most nearly means:",
            options=["lengthy", "terse", "confused", "scholarly", "ancient"],
            correct_answer="terse",
            difficulty=0.5,
            topic="Vocabulary",
            tags=["definition"],
        ),
        QuestionCreate(
            question_text="Which word best completes: The speaker's _____ remarks offended many in the audience.",
            options=["benevolent", "laudatory", "vitriolic", "concise", "ambiguous"],
            correct_answer="vitriolic",
            difficulty=0.65,
            topic="Vocabulary",
            tags=["sentence completion"],
        ),
        QuestionCreate(
            question_text="PRAGMATIC is to IDEALISTIC as _____ is to _____.",
            options=["practical : theoretical", "theory : practice", "real : fake", "simple : complex", "old : new"],
            correct_answer="practical : theoretical",
            difficulty=0.7,
            topic="Vocabulary",
            tags=["analogy"],
        ),
        QuestionCreate(
            question_text="Which word does not belong with the others?",
            options=["ephemeral", "transient", "permanent", "fleeting", "evanescent"],
            correct_answer="permanent",
            difficulty=0.45,
            topic="Vocabulary",
            tags=["classification"],
        ),
        # --- Logical reasoning (6) ---
        QuestionCreate(
            question_text="All mammals are warm-blooded. All whales are mammals. What can be concluded?",
            options=["Whales are cold-blooded.", "Whales are warm-blooded.", "Some mammals are not warm-blooded.", "No whales are mammals.", "Mammals are whales."],
            correct_answer="Whales are warm-blooded.",
            difficulty=0.35,
            topic="Logical reasoning",
            tags=["syllogism", "deduction"],
        ),
        QuestionCreate(
            question_text="If the meeting is on Tuesday, then Sarah will attend. Sarah did not attend. What follows?",
            options=["The meeting was on Tuesday.", "The meeting was not on Tuesday.", "Sarah was sick.", "The meeting was cancelled.", "Nothing can be concluded."],
            correct_answer="The meeting was not on Tuesday.",
            difficulty=0.5,
            topic="Logical reasoning",
            tags=["contrapositive", "logic"],
        ),
        QuestionCreate(
            question_text="Exactly one of these statements is true: (1) Box A is red. (2) Box B is blue. (3) Box A is not red. Which must be true?",
            options=["Box A is red.", "Box B is blue.", "Box A is not red.", "(1) is true.", "(3) is true."],
            correct_answer="(3) is true.",
            difficulty=0.8,
            topic="Logical reasoning",
            tags=["paradox", "self-reference"],
        ),
        QuestionCreate(
            question_text="Some poets are musicians. All musicians are artists. Which conclusion is valid?",
            options=["All poets are artists.", "No poets are artists.", "Some poets are artists.", "All artists are musicians.", "Some artists are not musicians."],
            correct_answer="Some poets are artists.",
            difficulty=0.55,
            topic="Logical reasoning",
            tags=["syllogism"],
        ),
        QuestionCreate(
            question_text="If it rains, the game is cancelled. The game was not cancelled. Which must be true?",
            options=["It rained.", "It did not rain.", "The game was postponed.", "The game was played.", "None of the above."],
            correct_answer="It did not rain.",
            difficulty=0.4,
            topic="Logical reasoning",
            tags=["conditional", "negation"],
        ),
        QuestionCreate(
            question_text="Three people each make one statement. Alice: Bob is lying. Bob: Carol is lying. Carol: Alice is lying. If exactly one is telling the truth, who is lying?",
            options=["Only Alice", "Only Bob", "Only Carol", "Alice and Bob", "All three"],
            correct_answer="Alice and Bob",
            difficulty=0.85,
            topic="Logical reasoning",
            tags=["puzzle", "truth-tellers"],
        ),
    ]


def main() -> None:
    """Connect to DB, seed questions via QuestionService, then close."""
    connect_db()
    service = QuestionService()
    questions = build_seed_questions()
    created = service.insert_many(questions)
    close_db()
    print(f"Seeded {len(created)} questions.")
    by_topic: dict[str, int] = {}
    for q in created:
        by_topic[q.topic] = by_topic.get(q.topic, 0) + 1
    for topic, count in sorted(by_topic.items()):
        print(f"  {topic}: {count}")


if __name__ == "__main__":
    main()
