"""Контрольна точка 1: CLI-чат з історією й вартістю після кожної відповіді.

    uv run python scripts/chat.py

Тестів тут немає: це перший живий контакт з API. Вимоги:
- Conversation з agent.pricing зберігає історію; кожен запит відправляє всю історію;
- після відповіді друкуй її текст і format_cost_line(...) з agent.pricing;
- команда /reset очищає історію, /exit — вихід;
- ключ і модель — з .env у корені (load_dotenv), без хардкоду;
- Ctrl+C не друкує traceback.
Подивись, як росте вартість кожного наступного кроку, і поясни собі чому (розділ 1.1).
"""
import asyncio


async def main() -> None:
    # TODO(CP1)
    raise NotImplementedError


if __name__ == "__main__":
    asyncio.run(main())
