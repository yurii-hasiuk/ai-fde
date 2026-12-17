from typing import Literal

from pydantic import BaseModel

AccessLevel = Literal["public", "internal"]


class Page(BaseModel):
    doc_id: str
    page: int
    text: str


class Chunk(BaseModel):
    id: str
    doc_id: str
    page: int
    text: str
    fiscal_year: int
    access_level: AccessLevel = "public"


class User(BaseModel):
    id: str
    clearance: list[AccessLevel]
