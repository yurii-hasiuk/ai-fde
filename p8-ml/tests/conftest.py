import numpy as np
import pandas as pd
import pytest

TEMPLATES = {
    "billing": ["Мені двічі списали оплату за {m}", "Повернення коштів за {m} досі не прийшло",
                "Неправильна сума в рахунку за {m}", "Як змінити картку для оплати {m}"],
    "delivery": ["Замовлення за {m} досі не доставлено", "Кур'єр не приїхав, посилка за {m}",
                 "Трекінг не оновлюється вже тиждень з {m}", "Посилку за {m} доставили пошкодженою"],
    "account": ["Не можу увійти в акаунт з {m}", "Як змінити пароль, остання спроба {m}",
                "Акаунт заблоковано після входу {m}", "Не приходить код підтвердження з {m}"],
}
MONTHS = ["січень", "лютий", "березень", "квітень", "травень", "червень"]


@pytest.fixture
def tickets():
    texts, labels = [], []
    for label, templates in TEMPLATES.items():
        for t in templates:
            for m in MONTHS:
                texts.append(t.format(m=m))
                labels.append(label)
    return texts, labels


@pytest.fixture
def churn():
    """Синтетичний відтік з навмисним витоком: days_since_last_login пораховано після відтоку."""
    rng = np.random.default_rng(7)
    n = 2000
    df = pd.DataFrame({"tenure_months": rng.integers(1, 60, n),
                       "support_tickets_90d": rng.poisson(1.2, n)})
    logit = -1.2 - 0.03 * df.tenure_months + 0.45 * df.support_tickets_90d
    df["churned"] = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    df["days_since_last_login"] = np.where(df.churned == 1, rng.integers(30, 120, n), rng.integers(0, 10, n))
    return df
