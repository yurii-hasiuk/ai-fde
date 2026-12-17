"""Контрольна точка 1, юніт-тести допоміжних функцій."""
import pandas as pd
import pytest

from mlbase.leakage import single_feature_auc

Y = pd.Series([0, 0, 1, 1])


@pytest.mark.parametrize(("x", "auc"), [
    ([1, 2, 3, 4], 1.0),      # ідеально розділяє
    ([4, 3, 2, 1], 1.0),      # «перевернута» — так само підозріла
    ([1, 3, 2, 4], 0.75),
])
def test_single_feature_auc(x, auc):
    assert single_feature_auc(pd.Series(x), Y) == pytest.approx(auc)
