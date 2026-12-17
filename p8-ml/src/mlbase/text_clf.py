"""Базова модель і порівняння (контрольна точка 2, розділ 8.3 посібника).

Порядок роботи: split → build_baseline → evaluate → results_table. Тести: tests/test_cp2_baseline.py.
"""
from sklearn.pipeline import Pipeline


def build_baseline() -> Pipeline:
    """make_pipeline(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
                     LogisticRegression(max_iter=1000, class_weight="balanced")).

    Пастка:
        TF-IDF, навчений на всьому датасеті до розбиття, «бачить» слова з тесту — це теж витік.
        У Pipeline векторизатор вчиться лише на тому, що передали в fit().
    """
    raise NotImplementedError


def split(texts: list[str], labels: list[str], test_size: float = 0.25,
          seed: int = 42) -> tuple[list[str], list[str], list[str], list[str]]:
    """train_test_split(..., stratify=labels, random_state=seed) → (x_train, x_test, y_train, y_test) списками.

    Чому stratify:
        Без нього рідкісний клас може майже не потрапити в тест, і macro-F1 стрибатиме від seed до seed.
    """
    raise NotImplementedError


def evaluate(model: Pipeline, texts: list[str], labels: list[str]) -> dict[str, float]:
    """{"macro_f1": f1_score(..., average="macro"), "latency_ms_per_1k": мс на 1 000 передбачень}.

    Чому macro:
        Accuracy на незбалансованих класах ховає те, що модель ігнорує рідкісний клас.
    Затримку міряй через time.perf_counter() навколо model.predict(texts).
    """
    raise NotImplementedError


def results_table(rows: dict[str, dict[str, float]]) -> str:
    """Markdown-таблиця для README.

    Заголовок: "| Підхід | macro-F1 | Вартість 1 000 передбачень, $ | Затримка на 1 000, мс |", потім "| --- | ... |".
    Рядок: "| назва | 0.912 | 0.0000 | 3 |" — F1 з 3 знаками, вартість з 4 (за замовчуванням 0), затримка ціла.
    """
    raise NotImplementedError
