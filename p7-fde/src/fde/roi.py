"""ROI з діапазоном (tests/test_cp2_roi.py, розділи 7.6 і 7.8 посібника).

- annual_benefit: години, заощаджені за рік × вартість години + уникнуті інциденти × їхня вартість;
- annual_operating_cost: 12 × (виклики LLM на всі одиниці + інфраструктура + підтримка);
- roi(s, c, years): (years × користь − (розробка + years × операційні витрати)) / ці витрати;
  years < 1 → ValueError;
- payback_months: місяців до окупності розробки; None, якщо чистий щомісячний ефект ≤ 0.
"""
from pydantic import BaseModel, Field


class Costs(BaseModel):
    development: float = Field(ge=0)
    llm_per_unit: float = Field(ge=0)
    infra_per_month: float = Field(ge=0)
    support_per_month: float = Field(ge=0)


class Scenario(BaseModel):
    name: str
    units_per_month: float = Field(gt=0)
    minutes_saved_per_unit: float
    hourly_rate: float = Field(gt=0)
    incidents_avoided_per_year: float = Field(ge=0)
    incident_cost: float = Field(ge=0)


def hours_saved_per_year(s: Scenario) -> float:
    """units_per_month × 12 × minutes_saved_per_unit / 60.

    Приклад (розділ 7.8): 84 договори × 12 × 18 хв / 60 = 302,4 години.
    Тест: test_cp2_roi.py::test_hours_saved
    """
    raise NotImplementedError


def annual_benefit(s: Scenario) -> float:
    """hours_saved_per_year × hourly_rate + incidents_avoided_per_year × incident_cost.

    Чесно:
        Уникнуті інциденти — оцінка, узгоджена з клієнтом, а не факт. Тому вона в окремому доданку:
        на демо видно, яка частина ROI тримається на припущенні.
    """
    raise NotImplementedError


def annual_operating_cost(c: Costs, s: Scenario) -> float:
    """12 × (units_per_month × llm_per_unit + infra_per_month + support_per_month)."""
    raise NotImplementedError


def roi(s: Scenario, c: Costs, years: int = 1) -> float:
    """(years × користь − витрати) / витрати, де витрати = development + years × операційні; years < 1 → ValueError.

    Чому кілька років:
        Розробка — разова, тому перший рік майже завжди виглядає гірше. Показуй і рік, і два.
    """
    raise NotImplementedError


def payback_months(s: Scenario, c: Costs) -> float | None:
    """development / чистий щомісячний ефект; None, якщо ефект ≤ 0 (не окупиться ніколи)."""
    raise NotImplementedError
