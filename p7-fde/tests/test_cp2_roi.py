"""ROI з діапазоном. Числа — з наскрізного кейсу в розділі 7.8 посібника."""
import pytest

from fde.roi import (
    Costs,
    Scenario,
    annual_benefit,
    annual_operating_cost,
    hours_saved_per_year,
    payback_months,
    roi,
)

COSTS = Costs(development=40_000, llm_per_unit=0.60, infra_per_month=200, support_per_month=240)
PESS = Scenario(name="песимістичний", units_per_month=84, minutes_saved_per_unit=18, hourly_rate=45,
                incidents_avoided_per_year=0.5, incident_cost=30_000)
OPT = PESS.model_copy(update={"name": "оптимістичний", "minutes_saved_per_unit": 26,
                              "incidents_avoided_per_year": 1.0})


def test_hours_saved():
    assert hours_saved_per_year(PESS) == pytest.approx(302.4)


def test_benefit():
    assert annual_benefit(PESS) == pytest.approx(13_608 + 15_000)
    assert annual_benefit(OPT) == pytest.approx(19_656 + 30_000)


def test_operating_cost():
    assert annual_operating_cost(COSTS, PESS) == pytest.approx(604.8 + 2_400 + 2_880)


@pytest.mark.parametrize(("scenario", "years", "expected"), [
    (PESS, 1, -0.38), (PESS, 2, 0.11), (OPT, 1, 0.08), (OPT, 2, 0.92),
])
def test_roi_matches_handbook(scenario, years, expected):
    assert roi(scenario, COSTS, years) == pytest.approx(expected, abs=0.005)


def test_payback():
    assert payback_months(OPT, COSTS) == pytest.approx(40_000 / ((49_656 - 5_884.8) / 12))
    losing = PESS.model_copy(update={"minutes_saved_per_unit": 0, "incidents_avoided_per_year": 0})
    assert payback_months(losing, COSTS) is None


def test_validation():
    with pytest.raises(ValueError):
        roi(PESS, COSTS, years=0)
