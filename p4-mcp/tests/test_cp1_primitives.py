"""Контрольна точка 1: інструменти, ресурси, промпт — через справжній MCP-клієнт у процесі."""
from conftest import connect, error_text, payload


async def test_exposes_three_tools(server):
    async with connect(server) as client:
        names = {t.name for t in (await client.list_tools()).tools}
        assert names == {"qbank_search", "qbank_build_quiz", "qbank_add"}


async def test_level_bounds_are_in_the_schema(server):
    async with connect(server) as client:
        tools = {t.name: t for t in (await client.list_tools()).tools}
        level = tools["qbank_search"].input_schema["properties"]["level"]
        text = str(level)
        assert "4" in text and "1" in text, "модель має бачити межі рівня в схемі"


async def test_search(server):
    async with connect(server) as client:
        found = payload(await client.call_tool("qbank_search", {"query": "event loop"}))
        assert found[0]["id"] == "py-001"
        assert set(found[0]) == {"id", "text", "topic", "level"}


async def test_invalid_level_is_reported_to_the_model(server):
    async with connect(server) as client:
        msg = error_text(await client.call_tool("qbank_search", {"query": "x", "level": 9}))
        assert "level" in msg


async def test_unknown_topic_error_lists_available_topics(server):
    async with connect(server) as client:
        # Текст помилки — підказка для моделі, як виправити виклик
        msg = error_text(await client.call_tool("qbank_search", {"query": "", "topic": "kubernetes"}))
        assert "kubernetes" in msg and "python" in msg and "angular" in msg


async def test_build_quiz_is_reproducible_with_seed(server):
    async with connect(server) as client:
        args = {"topic": "llm", "level": 2, "n": 1, "seed": 7}
        first = payload(await client.call_tool("qbank_build_quiz", args))
        second = payload(await client.call_tool("qbank_build_quiz", args))
        assert first == second and len(first) == 1


async def test_build_quiz_explains_shortage(server):
    async with connect(server) as client:
        msg = error_text(await client.call_tool("qbank_build_quiz", {"topic": "angular", "level": 4, "n": 5}))
        assert "1" in msg and "5" in msg      # скільки є і скільки просили


async def test_add_then_search(server):
    async with connect(server) as client:
        new = {"id": "k8s-001", "text": "Що таке Pod у Kubernetes?", "topic": "devops", "level": 1}
        assert payload(await client.call_tool("qbank_add", new)) == "k8s-001"
        found = payload(await client.call_tool("qbank_search", {"query": "pod", "topic": "devops"}))
        assert [q["id"] for q in found] == ["k8s-001"]


async def test_add_duplicate_and_invalid(server):
    async with connect(server) as client:
        dup = {"id": "py-001", "text": "Дублікат питання", "topic": "python", "level": 1}
        assert "py-001" in error_text(await client.call_tool("qbank_add", dup))
        short = {"id": "x-1", "text": "Хм", "topic": "python", "level": 1}
        assert error_text(await client.call_tool("qbank_add", short))


async def test_resources(server):
    async with connect(server) as client:
        topics = (await client.read_resource("qbank://topics")).contents[0].text
        assert "python: 4" in topics
        levels = (await client.read_resource("qbank://levels")).contents[0].text
        assert levels.count("L") >= 4


async def test_prompt(server):
    async with connect(server) as client:
        prompts = {p.name for p in (await client.list_prompts()).prompts}
        assert "interview_plan" in prompts
        result = await client.get_prompt("interview_plan", {"role": "Angular Engineer", "level": "Middle"})
        text = result.messages[0].content.text
        assert "Angular Engineer" in text and "qbank" in text
