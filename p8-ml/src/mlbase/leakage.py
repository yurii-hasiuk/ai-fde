"""Розбиття за часом і пошук витоку (контрольна точка 1; розбір збою в станції 8).

Порядок роботи: temporal_split → single_feature_auc → suspicious_features → assert_features_before_cutoff.
Тести: tests/test_cp1_helpers.py, tests/test_cp1_leakage.py.
"""
import pandas as pd


def temporal_split(df: pd.DataFrame, time_col: str,
                   cutoff: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    """train — рядки строго раніше за cutoff, test — з cutoff і пізніше; порожня частина → ValueError.

    Чому не випадкове розбиття:
        Модель у продакшні передбачає майбутнє за минулим. Випадкове розбиття дає їй «підглянути»
        майбутнє в train, і метрика на тесті виходить кращою, ніж буде насправді.
    """
    raise NotImplementedError


def single_feature_auc(x: pd.Series, y: pd.Series) -> float:
    """ROC AUC однієї ознаки як «моделі»: max(auc, 1 − auc), де auc = roc_auc_score(y, x).

    Чому max:
        AUC 0,02 так само підозрілий, як 0,98: ознака просто «перевернута».

    Тест: test_cp1_helpers.py::test_single_feature_auc
    """
    raise NotImplementedError


def suspicious_features(X: pd.DataFrame, y: pd.Series, threshold: float = 0.95) -> dict[str, float]:
    """Числові ознаки (X.select_dtypes("number")) з single_feature_auc >= threshold.

    Повернути {ознака: auc, округлений до 3 знаків}, від найбільшого до найменшого.
    Одна ознака, що поодинці майже ідеально передбачає ціль, — перший кандидат на витік.
    """
    raise NotImplementedError


def assert_features_before_cutoff(events: pd.DataFrame, entity_col: str, time_col: str,
                                  cutoffs: pd.Series) -> None:
    """Кожна подія, з якої рахується ознака, сталася раніше за дату зрізу своєї сутності.

    Що зробити:
        events.merge(cutoffs.rename("cutoff"), left_on=entity_col, right_index=True, how="left");
        сутність без дати зрізу → ValueError; події з time >= cutoff →
        AssertionError(f"{кількість} подій після дати зрізу (сутності: ...)").

    Best practice:
        Цю перевірку запускають у пайплайні підготовки даних при кожному перенавчанні, а не один раз.
    """
    raise NotImplementedError
