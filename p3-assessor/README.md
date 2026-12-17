# p3 · Асистент технічного асесменту на LangGraph

**Станція 3 посібника** · 4 тижні · Agentic Frameworks: L3, Human-in-the-loop: L2

Агент читає знеособлене резюме, складає план співбесіди з твоєї бази питань і зупиняється, щоб ти його погодив, виправив або повернув з коментарем. Стан переживає перезапуск сервера, кроки видно в браузері наживо. Проєкт напряму з твоєї роботи асесора, тому на співбесіді його легко розповісти з реальною мотивацією.

Лише знеособлені дані: замість імен — ідентифікатори. Реальні резюме — тільки з дозволу, інакше генеруй синтетичні.

## Як працювати

```bash
cd p3-assessor && uv sync
uv run pytest -k cp1
uv run pytest -m integration    # CP3 з PostgreSQL: DATABASE_URL=postgresql://admin:admin@localhost:5433/assessor
```

PostgreSQL можна взяти з p2: `docker compose -f ../p2-rag/db/docker-compose.yml up -d` і `CREATE DATABASE assessor`.

Граф отримує LLM і сповіщення через `Deps`. У тестах це фейки з `tests/conftest.py` з лічильниками викликів, тому всі офлайн-тести працюють без API і без витрат.

## Контрольні точки

| CP | Тиждень | Що робиш | Тести |
| --- | --- | --- | --- |
| 1 | 12 | `InterviewPlan`, `State`, лінійний граф | `test_cp1_*` |
| 2 | 13 | Людина в циклі: approve, edit, reject, ескалація, сповіщення | `test_cp2_*` |
| 3 | 13 | Персистентність: InMemory → PostgreSQL | `test_cp3_*` |
| 4 | 14 | FastAPI + SSE, мінімальний Angular (не більше дня) | `test_cp4_*` |
| 5 | 15 | Справжні LLM-залежності (`llm.py`), qbank як джерело питань, пам'ять правок | живий прогін |

### CP1. Стан і лінійний граф

<details><summary>Підказка 1</summary>

З Pydantic-станом вузол отримує об'єкт моделі (`state.resume`), а повертає словник з оновленнями лише тих полів, що змінилися. Reducer для списку задається так само, як у TypedDict: `Annotated[list[str], operator.add]`.
</details>

<details><summary>Підказка 2</summary>

Вузли оголошуй усередині `build_graph` як замикання над `deps`: так кожен вузол бачить залежності, а граф лишається тестованим.
</details>

### CP2. Людина в циклі

Тест `test_notification_sent_once_per_draft_despite_resume` відтворює збій 1 з розділу 3.5. Якщо покладеш `notifier` у вузол з `interrupt()`, тест покаже дубль.

<details><summary>Підказка 1</summary>

`human_review` повертає `Command(update={...}, goto="finalize" | "draft_plan")`. Щоб LangGraph знав можливі переходи, у `add_node` передай `destinations=("finalize", "draft_plan")`.
</details>

<details><summary>Підказка 2</summary>

Порядок вузлів: `draft_plan → notify_reviewer → human_review`. При reject граф повертається в `draft_plan`, і новий план знову проходить через `notify_reviewer` — одне сповіщення на кожну версію плану.
</details>

<details><summary>Підказка 3</summary>

`thread_id` у вузлі: додай другий параметр `config: RunnableConfig` і читай `config["configurable"]["thread_id"]`. Ескалацію перевіряй до повернення в `draft_plan`: `if state.attempts >= MAX_ATTEMPTS`.
</details>

### CP3. Персистентність

Тест «перезапуску» створює новий екземпляр графа з тим самим checkpointer. Після цього руками перевір те саме з PostgreSQL: запусти FastAPI, дійди до паузи, зупини процес, запусти знову і погодь план.

<details><summary>Підказка</summary>

`AsyncPostgresSaver.from_conn_string(url)` — асинхронний контекстний менеджер; `await saver.setup()` один раз створює таблиці. У FastAPI відкривай його в `lifespan`, а не на кожен запит.
</details>

### CP4. API і стримінг

<details><summary>Підказка 1</summary>

`StreamingResponse(async_generator(), media_type="text/event-stream")`. Генератор проходить по `graph.astream(inputs, config, stream_mode="updates")`; кожен chunk — словник `{назва_вузла: оновлення}` або `{"__interrupt__": (Interrupt(...),)}`.
</details>

<details><summary>Підказка 2</summary>

`EventSource` у браузері вміє лише GET, тому в Angular читай POST-стрім через `fetch` і `response.body.getReader()`, розбиваючи текст за `\n\n`.
</details>

### CP5. Живий агент

Реалізуй `llm.py`, підключи qbank з p0 і прожени 10 синтетичних резюме. Додай довгострокову пам'ять: схвалені правки планів зберігай у `store` і підтягуй як приклади для схожих профілів (розділ 3.3).

## L2 і L3

- **L2:** CP1–CP4, живий прогін на 10 резюме.
- **L3:** PostgreSQL-checkpointer у продакшн-режимі (`lifespan`, пул з'єднань); пам'ять правок через store з вимірюваним ефектом (частка планів, погоджених без правок, до і після); тест відновлення зі стану попередньої версії (розділ 3.5, збій 3); Mermaid-схема графа в README (`graph.get_graph().draw_mermaid()`).

## Пастки

- Побічні ефекти у вузлі з `interrupt()` (збій 1).
- Кілька `interrupt()` в одному вузлі з умовою від LLM (збій 2).
- Повний текст резюме в стані: checkpoint пишеться після кожного кроку. Тримай ID документа.
- Один `thread_id` на всіх: змішування співбесід різних кандидатів — це інцидент безпеки.

## Перед тим як сказати «готово»

- Що станеться з тредом, який чекає погодження, якщо задеплоїти нову версію з новим полем у стані?
- Як знайти, на якому вузлі граф зациклився, маючи лише `thread_id`?
- Чому `notify_reviewer` — окремий вузол, а не рядок перед `interrupt()`?

## README для портфоліо

```markdown
# Асистент технічного асесменту
LangGraph-агент: резюме → профіль → план співбесіди з бази питань → погодження людиною
(approve / edit / reject) → фідбек. Стан у PostgreSQL переживає перезапуск, кроки — наживо через SSE.

| Метрика | Значення |
| --- | --- |
| Планів погоджено без правок | x з 10 |
| Вартість одного плану | $0.0xx |
| p95 затримки до першого плану | x с |

[Mermaid-схема графа]
```
