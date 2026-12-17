# p0 · qbank — CLI для бази питань асесменту

**Розділ 0 посібника** · 1–2 тижні · Python: Basic → L2

Невелика утиліта над твоєю базою питань для асесментів. Вона здається простою, але далі на ній тримається половина портфоліо: у станції 3 qbank стає інструментом агента, у станції 4 — ядром MCP-сервера. Тому код тут має бути чистим, типізованим і з тестами.

Головна мета — **написати Python руками**. Coding-агента використовуй для рев'ю вже готового коду, а не для того, щоб він писав за тебе.

## Як працювати

```bash
cd p0-qbank
uv sync                                  # встановить залежності в .venv
uv run pytest tests/test_cp1_models.py   # тести однієї контрольної точки
uv run pytest -k cp1                     # усі тести CP1
uv run pytest                            # усе
uv run ruff check . && uv run mypy src   # якість
```

На старті всі тести червоні: функції в `src/qbank/` порожні (`raise NotImplementedError`), а вимоги описані в docstring кожного модуля. Твоє завдання — зробити тести зеленими. **Тести не змінюй**: якщо вважаєш, що тест неправильний, спершу запиши чому, а потім звір із підказкою рівня 3.

## Контрольні точки

| CP | Час | Що робиш | Тести | Готово, коли |
| --- | --- | --- | --- | --- |
| 1 | 3–4 год | `Question` і `load_questions` | `test_cp1_*` | усі тести зелені |
| 2 | 3 год | `QuestionBank`: пошук, фільтри, статистика | `test_cp2_*` | усі тести зелені |
| 3 | 2–3 год | CLI на typer | `test_cp3_*` | усі тести зелені, `uv run qbank search "event loop" --data data/questions.sample.json` працює |
| 4 | 2 год | Якість і CI | — | `ruff` і `mypy --strict` без помилок, CI зелений |

### CP1. Модель і завантаження

Опиши `Question` у `models.py` і `load_questions` у `loader.py`. Тестові дані в `data/`: два невалідні записи в JSON (порожній `id` і `level: 7`) і один у CSV (`level: abc`) — це навмисно.

<details><summary>Підказка 1 — напрямок</summary>

Pydantic уміє все потрібне декларативно: обмеження через `Field`, обрізання пробілів і заборону зайвих полів через `model_config`. Власна логіка потрібна лише для `topic` і `tags` — це `@field_validator`.
</details>

<details><summary>Підказка 2 — структура</summary>

```python
class Question(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    id: str = Field(min_length=1)
    ...
    @field_validator("tags")
    @classmethod
    def _normalize_tags(cls, v: list[str]) -> list[str]: ...
```

У `load_questions`: окрема функція читає «сирі» рядки (`list[dict]`) з JSON або CSV, основна — валідує кожен у `try/except ValidationError`.
</details>

<details><summary>Підказка 3 — ключова ідея</summary>

`enumerate(rows, start=1)` дає номер рядка з 1. Текст помилки збирай з `e.errors()`: у кожної помилки є `loc` (кортеж із назвою поля) і `msg`. Для дублікатів тримай `set` уже бачених id. У CSV усе приходить рядками: `level` "2" Pydantic сам перетворить на `int`, а "abc" — дасть помилку, тож спеціальна обробка не потрібна. Теги з CSV розбий по `;` до валідації.
</details>

### CP2. Пошук і статистика

<details><summary>Підказка 1 — напрямок</summary>

Зберігай питання в `dict[str, Question]` за id — це дає швидкий `get` і перевірку дублікатів. Пошук — один прохід по всіх питаннях: відфільтрувати, порахувати score, відсортувати.
</details>

<details><summary>Підказка 2 — структура</summary>

```python
haystack = " ".join([q.text, *q.tags]).lower()
score = sum(1 for w in words if w in haystack)
scored.sort(key=lambda s: (-s[0], s[1].level, s[1].id))
```
</details>

<details><summary>Підказка 3 — ключова ідея</summary>

Сортування за кортежем — ідіоматичний спосіб задати кілька критеріїв: мінус перед score дає спадання. Для підрахунків — `collections.Counter`. `dict(sorted(counter.items()))` дає словник, відсортований за ключем.
</details>

### CP3. CLI

<details><summary>Підказка 1 — напрямок</summary>

typer будує CLI з підписів функцій: аргумент функції без значення за замовчуванням — позиційний аргумент, зі значенням — опція `--name`. Межі для `--level` задаються через `typer.Option(min=1, max=4)`.
</details>

<details><summary>Підказка 2 — структура</summary>

```python
@app.command()
def search(query: str = typer.Argument(""), topic: str | None = None,
           level: Annotated[int | None, typer.Option(min=1, max=4)] = None,
           limit: int = 10, data: Path | None = None) -> None: ...
```
</details>

<details><summary>Підказка 3 — ключова ідея</summary>

Друкуй через `typer.echo`, а для ненульового коду виходу — `raise typer.Exit(code=1)`. Тести запускають CLI через `typer.testing.CliRunner` і перевіряють `result.output` та `result.exit_code`.
</details>

### CP4. Якість і CI

Увімкни проєкт у `.github/workflows/ci.yml` у корені репозиторію (рядок `matrix.project`). Пройди `mypy --strict`: найчастіше доведеться дописати типи повернення.

## L2 і L3

- **L2 (мінімум):** CP1–CP4.
- **L3:** заміни пошук за підрядком на BM25 (`rank-bm25`) і доведи тестом, що на запиті з двох слів ранжування стало кращим; додай команду `add` з інтерактивним введенням; покрий `loader` property-based тестом (`hypothesis`): будь-який валідний `Question`, записаний у JSON і прочитаний назад, дорівнює собі.

## Пастки

- `def f(tags=[])` — змінюваний аргумент за замовчуванням (пастка 4, розділ 0.6). Для Pydantic це не проблема: `Field(default_factory=list)`.
- Голий `except:` у завантажувачі сховає справжню помилку. Лови `ValidationError`.
- `print()` замість логера: у станції 4 цей код опиниться всередині stdio MCP-сервера, де stdout належить протоколу.

## Перед тим як сказати «готово»

- Чому валідацію роблять на межі системи, а не в кожній функції?
- Що станеться з CLI, якщо файл даних містить 10 000 невалідних рядків? Чи зрозуміє користувач, що робити?
- Чим `TypedDict` відрізняється від `BaseModel` і чому тут `BaseModel`?

## README для портфоліо

```markdown
# qbank
CLI для бази питань технічних асесментів: валідація, пошук, статистика.

- Дані: N питань, M тем, рівні L1–L4 з матриці компетенцій
- Стек: Python 3.12, Pydantic, typer, structlog, pytest, ruff, mypy --strict, GitHub Actions
- Покриття тестами: X%   (uv run pytest --cov)

Що далі: qbank став інструментом агента (p3) і MCP-сервером (p4).
```
