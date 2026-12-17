"""Статистика evals (контрольна точка 3). Формули й числові приклади — розділ 5.4 посібника.

Тести: tests/test_cp3_stats.py.
"""


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% довірчий інтервал Вільсона для частки k/n, обрізаний до [0, 1]; n = 0 → ValueError.

    Формула:
        p = k/n, d = 1 + z²/n, центр = (p + z²/2n) / d, половина = z·√(p(1−p)/n + z²/4n²) / d

    Чому не p ± 1.96·√(p(1−p)/n):
        Звичайна формула дає нульову ширину при 50/50 і виходить за межі [0, 1] на краях.

    Перевірка: wilson(42, 50) ≈ (0.715, 0.917)
    """
    raise NotImplementedError


def mcnemar_exact(b: int, c: int) -> float:
    """Точний двобічний тест Мак-Немара для попарного порівняння двох версій на тих самих прикладах.

    b — стара пройшла, нова ні; c — навпаки. p = min(1, 2 · Σ_{i=0..min(b,c)} C(b+c, i) / 2^(b+c)).
    b = c = 0 → 1.0.

    Перевірка: mcnemar_exact(2, 14) ≈ 0.0042; mcnemar_exact(3, 5) ≈ 0.727
    """
    raise NotImplementedError


def judge_agreement(judge: list[bool], human: list[bool]) -> dict[str, float]:
    """{"tpr", "tnr", "agreement"} судді відносно людини.

    tpr — частка людських PASS, які суддя теж назвав PASS; tnr — те саме для FAIL.
    Різна довжина, порожні списки або відсутність PASS чи FAIL у людини → ValueError.

    Чому не лише agreement:
        84% згоди при 70 PASS і 30 FAIL може означати, що суддя пропускає кожну третю погану відповідь.
    """
    raise NotImplementedError


def corrected_pass_rate(observed: float, tpr: float, tnr: float) -> float:
    """Оцінка справжньої частки PASS за показами судді: (observed + tnr − 1) / (tpr + tnr − 1), у [0, 1].

    tpr + tnr <= 1 → ValueError: такий суддя не кращий за підкидання монетки.
    """
    raise NotImplementedError
