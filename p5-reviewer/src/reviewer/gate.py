"""Регресійний гейт для CI (контрольна точка 4).

    uv run eval-gate evals/baseline.json evals/current.json

Порядок роботи: format_failure → regression_gate → main. Тести: tests/test_cp4_gate.py.
"""
import sys

METRICS = ("precision", "recall")


def format_failure(metric: str, baseline: float, current: float) -> str:
    """"recall: 70.0% → 60.0% (−10.0 п.п.)" — відсотки й падіння з одним знаком після крапки.

    Тест: test_cp4_gate.py::test_format_failure
    """
    raise NotImplementedError


def regression_gate(baseline: dict[str, float], current: dict[str, float],
                    max_drop: float = 0.05) -> list[str]:
    """Список format_failure для кожної метрики з METRICS, що впала БІЛЬШЕ ніж на max_drop.

    Пастка:
        0.80 − 0.75 у float — це 0.05000000000000004 > 0.05. Порівнюй з невеликим допуском (+1e-9),
        інакше падіння рівно на 5 п.п. помилково зупинить CI.
    """
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    """Прочитати два JSON (шляхи з argv або sys.argv[1:]), надрукувати "РЕГРЕСІЯ ..." для кожної
    регресії або "Регресій немає", повернути 1 або 0 (стане кодом виходу процесу)."""
    args = argv if argv is not None else sys.argv[1:]
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
