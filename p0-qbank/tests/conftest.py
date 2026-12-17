from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture
def sample_json() -> Path:
    return DATA / "questions.sample.json"


@pytest.fixture
def sample_csv() -> Path:
    return DATA / "questions.sample.csv"
