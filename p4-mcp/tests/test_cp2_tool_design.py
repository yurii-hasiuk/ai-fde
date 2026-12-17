"""Контрольна точка 2: якість описів — модель обирає інструмент саме за ними (розділ 4.4)."""
from conftest import connect


async def list_tools(server):
    async with connect(server) as client:
        return {t.name: t for t in (await client.list_tools()).tools}


async def test_descriptions_are_substantial(server):
    tools = await list_tools(server)
    for name, tool in tools.items():
        assert tool.description and len(tool.description) >= 80, f"{name}: опис закороткий"


async def test_search_and_quiz_descriptions_say_when_to_use_which(server):
    tools = await list_tools(server)
    quiz = tools["qbank_build_quiz"].description.lower()
    assert "пошук" in quiz or "search" in quiz, "опис quiz має пояснювати відмінність від пошуку"


async def test_every_parameter_is_explained(server):
    tools = await list_tools(server)
    for name in ("qbank_search", "qbank_build_quiz"):
        desc = tools[name].description
        for param in tools[name].input_schema["properties"]:
            assert param in desc, f"{name}: параметр {param} не пояснено в описі"
