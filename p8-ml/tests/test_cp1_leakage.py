"""Контрольна точка 1: розбиття за часом і пошук витоку (розбір збою в станції 8)."""
import pandas as pd
import pytest

from mlbase.leakage import assert_features_before_cutoff, suspicious_features, temporal_split


def test_temporal_split_has_no_overlap():
    df = pd.DataFrame({"t": pd.date_range("2025-01-01", periods=10, freq="MS"), "x": range(10)})
    train, test = temporal_split(df, "t", pd.Timestamp("2025-08-01"))
    assert train["t"].max() < test["t"].min()
    assert len(train) == 7 and len(test) == 3


def test_temporal_split_rejects_empty_side():
    df = pd.DataFrame({"t": pd.date_range("2025-01-01", periods=3, freq="MS")})
    with pytest.raises(ValueError):
        temporal_split(df, "t", pd.Timestamp("2030-01-01"))


def test_events_after_cutoff_are_caught():
    events = pd.DataFrame({"user": ["a", "a", "b"],
                           "t": pd.to_datetime(["2025-01-05", "2025-03-01", "2025-01-10"])})
    cutoffs = pd.Series(pd.to_datetime(["2025-02-01", "2025-02-01"]), index=["a", "b"])
    with pytest.raises(AssertionError, match="1 подій"):
        assert_features_before_cutoff(events, "user", "t", cutoffs)
    assert_features_before_cutoff(events[events.t < "2025-02-01"], "user", "t", cutoffs)


def test_missing_cutoff_is_an_error():
    events = pd.DataFrame({"user": ["x"], "t": pd.to_datetime(["2025-01-01"])})
    with pytest.raises(ValueError):
        assert_features_before_cutoff(events, "user", "t", pd.Series(dtype="datetime64[ns]"))


def test_leaky_feature_is_flagged(churn):
    flagged = suspicious_features(churn.drop(columns="churned"), churn.churned)
    assert list(flagged) == ["days_since_last_login"]
    assert flagged["days_since_last_login"] >= 0.99
