import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import index


def test_calculate_score_counts_correct_answers():
    questions = [
        {"quiz_type": "정답형", "answer": "O"},
        {"quiz_type": "점수형", "answer": "4"},
        {"quiz_type": "정답형", "answer": "X"},
    ]
    answers = {0: "O", 1: "4", 2: "X"}

    assert index.calculate_score(answers, questions) == 3


def test_load_questions_returns_multiple_items():
    questions = index.load_questions()

    assert len(questions) == 10
    assert sum(1 for q in questions if q.get("quiz_type") == "정답형") == 5
    assert sum(1 for q in questions if q.get("quiz_type") == "점수형") == 5
    assert all("question" in q and "quiz_type" in q for q in questions)
