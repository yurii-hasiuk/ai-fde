"""Контрольна точка 3: калібрування судді й статистика (розділ 5.4 посібника)."""
import pytest

from reviewer.stats import corrected_pass_rate, judge_agreement, mcnemar_exact, wilson


def test_wilson_matches_handbook():
    lo, hi = wilson(42, 50)
    assert (round(lo, 3), round(hi, 3)) == (0.715, 0.917)


def test_wilson_bounds():
    assert wilson(0, 10)[0] == 0.0 and wilson(10, 10)[1] == 1.0
    with pytest.raises(ValueError):
        wilson(0, 0)


def test_mcnemar():
    assert mcnemar_exact(2, 14) == pytest.approx(0.0042, abs=1e-4)
    assert mcnemar_exact(3, 5) == pytest.approx(0.7266, abs=1e-4)
    assert mcnemar_exact(0, 0) == 1.0


def test_judge_agreement_from_handbook_table():
    human = [True] * 70 + [False] * 30
    judge = [True] * 63 + [False] * 7 + [True] * 9 + [False] * 21
    m = judge_agreement(judge, human)
    assert m == pytest.approx({"tpr": 0.9, "tnr": 0.7, "agreement": 0.84})


def test_judge_agreement_needs_both_classes():
    with pytest.raises(ValueError):
        judge_agreement([True, True], [True, True])


def test_corrected_pass_rate():
    assert corrected_pass_rate(0.80, tpr=0.9, tnr=0.7) == pytest.approx(0.8333, abs=1e-3)
    assert corrected_pass_rate(0.95, tpr=0.9, tnr=0.7) == 1.0          # обрізається до [0, 1]
    with pytest.raises(ValueError):
        corrected_pass_rate(0.5, tpr=0.5, tnr=0.5)                     # суддя = монетка
