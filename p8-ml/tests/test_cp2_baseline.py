"""Контрольна точка 2: базова модель TF-IDF + логістична регресія і таблиця порівняння."""
from collections import Counter

from mlbase.text_clf import build_baseline, evaluate, results_table, split


def test_split_is_stratified(tickets):
    texts, labels = tickets
    _, _, y_tr, y_te = split(texts, labels, test_size=0.25)
    assert Counter(y_te) == {"billing": 6, "delivery": 6, "account": 6}
    assert len(y_tr) == 54


def test_baseline_learns(tickets):
    texts, labels = tickets
    x_tr, x_te, y_tr, y_te = split(texts, labels)
    model = build_baseline().fit(x_tr, y_tr)
    scores = evaluate(model, x_te, y_te)
    assert scores["macro_f1"] >= 0.9
    assert scores["latency_ms_per_1k"] > 0


def test_vectorizer_lives_inside_the_pipeline():
    # TF-IDF має вчитися лише на train: Pipeline гарантує це і в cross-validation
    model = build_baseline()
    assert any("tfidf" in name for name, _ in model.steps)


def test_results_table():
    table = results_table({"TF-IDF + LogReg": {"macro_f1": 0.912, "latency_ms_per_1k": 3.2},
                           "LLM few-shot": {"macro_f1": 0.95, "cost_per_1k": 1.2,
                                            "latency_ms_per_1k": 900_000}})
    lines = table.splitlines()
    assert lines[0].startswith("| Підхід | macro-F1")
    assert "| TF-IDF + LogReg | 0.912 | 0.0000 | 3 |" in lines
    assert "| LLM few-shot | 0.950 | 1.2000 | 900000 |" in lines
