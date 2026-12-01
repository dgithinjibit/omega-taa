"""Load and resolve the shared Grade 6-12 AI curriculum."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

_CURRICULUM_PATH = Path(__file__).resolve().parents[1] / "data" / "ai-curriculum.json"


class CurriculumModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class CurriculumSubStrand(CurriculumModel):
    id: str
    name: str
    lessons: int = Field(ge=1)
    learning_outcomes: tuple[str, str, str]
    key_inquiry_question: str
    suggested_experiences: tuple[str, ...] = Field(min_length=1)


class CurriculumStrand(CurriculumModel):
    id: str
    name: str
    sub_strands: tuple[CurriculumSubStrand, ...] = Field(min_length=1)


class GradeCurriculum(CurriculumModel):
    label: str
    school_stage: Literal["Upper Primary", "Junior School", "Senior School"]
    lessons_per_week: int = Field(ge=1)
    term_lessons: int = Field(ge=1)
    strands: tuple[CurriculumStrand, ...] = Field(min_length=1)


class AICurriculum(CurriculumModel):
    title: str
    alignment: str
    source: dict[str, str]
    grades: dict[str, GradeCurriculum]


class SelectedCurriculumStep(CurriculumModel):
    grade_level: int
    grade_label: str
    school_stage: str
    strand_name: str
    sub_strand_id: str
    sub_strand_name: str
    lessons: int
    learning_outcomes: tuple[str, str, str]
    key_inquiry_question: str
    suggested_experiences: tuple[str, ...]


class UnknownCurriculumStep(ValueError):
    """The selected grade or curriculum step does not exist."""


@lru_cache(maxsize=1)
def load_ai_curriculum() -> AICurriculum:
    return AICurriculum.model_validate_json(_CURRICULUM_PATH.read_text(encoding="utf-8"))


def get_curriculum_step(grade_level: int, step_id: str) -> SelectedCurriculumStep:
    curriculum = load_ai_curriculum()
    grade = curriculum.grades.get(str(grade_level))
    if grade is None:
        raise UnknownCurriculumStep(f"No AI curriculum is available for Grade {grade_level}.")

    for strand in grade.strands:
        for sub_strand in strand.sub_strands:
            if sub_strand.id == step_id:
                return SelectedCurriculumStep(
                    grade_level=grade_level,
                    grade_label=grade.label,
                    school_stage=grade.school_stage,
                    strand_name=strand.name,
                    sub_strand_id=sub_strand.id,
                    sub_strand_name=sub_strand.name,
                    lessons=sub_strand.lessons,
                    learning_outcomes=sub_strand.learning_outcomes,
                    key_inquiry_question=sub_strand.key_inquiry_question,
                    suggested_experiences=sub_strand.suggested_experiences,
                )

    raise UnknownCurriculumStep(f"Curriculum step {step_id!r} is not available for {grade.label}.")
