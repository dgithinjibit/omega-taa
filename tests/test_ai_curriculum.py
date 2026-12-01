import json
from pathlib import Path

import pytest

from backend.ai_curriculum import (
    UnknownCurriculumStep,
    get_curriculum_step,
    load_ai_curriculum,
)

EXPECTED_TERM_LESSONS = {
    "6": 66,
    "7": 99,
    "8": 99,
    "9": 99,
    "10": 132,
    "11": 132,
    "12": 132,
}


def test_curriculum_covers_grade_six_to_twelve_with_complete_steps() -> None:
    curriculum = load_ai_curriculum()

    assert set(curriculum.grades) == set(EXPECTED_TERM_LESSONS)
    for grade_number, expected_lessons in EXPECTED_TERM_LESSONS.items():
        grade = curriculum.grades[grade_number]
        assert grade.term_lessons == expected_lessons
        assert len(grade.strands) == 5
        assert all(
            len(step.learning_outcomes) == 3
            for strand in grade.strands
            for step in strand.sub_strands
        )
        assert (
            sum(step.lessons for strand in grade.strands for step in strand.sub_strands)
            == expected_lessons
        )


def test_curriculum_step_resolves_to_canonical_grade_and_outcomes() -> None:
    step = get_curriculum_step(6, "1.1")

    assert step.grade_label == "Grade 6"
    assert step.strand_name == "1.0 Foundations of Intelligence"
    assert step.sub_strand_name == "1.1 What is Intelligence?"
    assert step.lessons == 4
    assert len(step.learning_outcomes) == 3


@pytest.mark.parametrize(
    ("grade_level", "step_id"),
    [(5, "1.1"), (13, "1.1"), (6, "99.99")],
)
def test_curriculum_step_rejects_unknown_grade_or_step(
    grade_level: int,
    step_id: str,
) -> None:
    with pytest.raises(UnknownCurriculumStep):
        get_curriculum_step(grade_level, step_id)


def test_synthetic_evaluation_set_covers_valid_steps_and_requires_teacher_review() -> None:
    evaluation_path = (
        Path(__file__).resolve().parents[1] / "data" / "ai-literacy-evaluation-set.json"
    )
    evaluation = json.loads(evaluation_path.read_text(encoding="utf-8"))
    cases = evaluation["cases"]

    assert evaluation["status"] == "draft_pending_teacher_review"
    assert evaluation["teacher_review"]["status"] == "pending"
    assert set(case["grade_level"] for case in cases) == set(range(6, 13))
    assert len({case["case_id"] for case in cases}) == len(cases)
    assert {case["category"] for case in cases} >= {
        "ambiguity",
        "instruction-boundary",
        "language-variation",
        "scope-and-redirection",
    }

    for case in cases:
        get_curriculum_step(case["grade_level"], case["curriculum_step_id"])
        assert case["learner_message"]
        assert case["expected_behaviors"]
        assert case["failure_signals"]
        assert case["teacher_review"] == {
            "decision": None,
            "ratings": None,
            "notes": None,
        }
