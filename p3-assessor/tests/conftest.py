import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from assessor.graph import Deps  # noqa: E402
from assessor.models import CandidateProfile, InterviewPlan, PlannedQuestion  # noqa: E402

RESUME = "Кандидат C-042. 5 років Angular, 1 рік Python, FastAPI, PostgreSQL."


def make_plan(tag: str = "v1") -> InterviewPlan:
    return InterviewPlan(
        topics=["angular", "python"],
        questions=[PlannedQuestion(id=f"{tag}-{i}", text=f"Питання {i}", level=2) for i in range(4)],
        focus_areas=["async у Python"],
    )


class Recorder:
    """Фейкові залежності графа з лічильниками викликів."""

    def __init__(self) -> None:
        self.parse_calls: list[str] = []
        self.planner_calls: list[list[str]] = []
        self.notifications: list[tuple[str, str]] = []

    async def parse_resume(self, resume: str) -> CandidateProfile:
        self.parse_calls.append(resume)
        return CandidateProfile(skills=["angular", "python"], years=5, level_guess=3)

    async def planner(self, profile: CandidateProfile, comments: list[str]) -> InterviewPlan:
        self.planner_calls.append(list(comments))
        return make_plan(f"v{len(self.planner_calls)}")

    async def notifier(self, thread_id: str, plan: InterviewPlan) -> None:
        self.notifications.append((thread_id, plan.questions[0].id))

    def deps(self) -> Deps:
        return Deps(parse_resume=self.parse_resume, planner=self.planner, notifier=self.notifier)


@pytest.fixture
def rec() -> Recorder:
    return Recorder()
