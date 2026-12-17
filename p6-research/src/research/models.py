import operator
from typing import Annotated, Literal

from pydantic import BaseModel, Field

AgentName = Literal["filings", "news", "risks"]
DISCLAIMER = "Дослідницька записка, не інвестиційна порада."


class Source(BaseModel):
    id: str
    url: str
    excerpt: str


class SubReport(BaseModel):
    agent: AgentName
    summary: str = ""
    sources: list[Source] = Field(default_factory=list)
    cost_usd: float = 0.0
    error: str | None = None


class Note(BaseModel):
    company: str
    text: str
    cost_usd: float = 0.0


class State(BaseModel):
    company: str
    reports: Annotated[list[SubReport], operator.add] = Field(default_factory=list)
    note: Note | None = None
    total_cost_usd: float = 0.0
