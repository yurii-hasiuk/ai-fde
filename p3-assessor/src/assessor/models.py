"""Моделі даних графа.

CandidateProfile і PlannedQuestion готові. InterviewPlan і State — твої (CP1):

InterviewPlan:
- topics: щонайменше одна тема;
- questions: від 3 до 12 PlannedQuestion;
- focus_areas: список, за замовчуванням порожній.

State (Pydantic BaseModel — так кожне поле має значення за замовчуванням, розділ 3.5, збій 3):
- resume: str — єдине обов'язкове поле;
- profile: CandidateProfile | None; plan: InterviewPlan | None;
- comments: list[str] з reducer operator.add — коментарі reject накопичуються, а не перезаписуються;
- attempts: int — скільки разів складався план;
- status: "new" | "awaiting_review" | "approved" | "escalated";
- rubric_version: str = "v1" — приклад поля, доданого «пізніше».
"""
from typing import Literal

from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    skills: list[str]
    years: int = Field(ge=0)
    level_guess: int = Field(ge=1, le=4)


class PlannedQuestion(BaseModel):
    id: str
    text: str
    level: int = Field(ge=1, le=4)


class InterviewPlan(BaseModel):
    # TODO(CP1)
    pass


Status = Literal["new", "awaiting_review", "approved", "escalated"]


class State(BaseModel):
    # TODO(CP1)
    pass
