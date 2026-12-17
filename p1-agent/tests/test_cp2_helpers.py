"""Контрольна точка 2, юніт-тести допоміжних функцій."""
import pytest
from fakes import Block

from agent.classify import (
    TOOL_NAME,
    Classification,
    ClassificationError,
    build_classify_tool,
    find_tool_use,
    retry_messages,
)


def test_build_classify_tool():
    tool = build_classify_tool()
    assert tool["name"] == TOOL_NAME
    assert tool["input_schema"] == Classification.model_json_schema()
    assert tool["description"]


def test_find_tool_use_skips_text():
    blocks = [Block("text", text="Думаю..."), Block("tool_use", id="t1", name="classify", input={})]
    assert find_tool_use(blocks).id == "t1"


def test_find_tool_use_missing():
    with pytest.raises(ClassificationError):
        find_tool_use([Block("text", text="Не буду класифікувати")])


def test_retry_messages_does_not_mutate_and_answers_tool_use():
    history = [{"role": "user", "content": "q"}]
    content = [Block("tool_use", id="t9", name="classify", input={})]
    new = retry_messages(history, content, "t9", "level: must be <= 4")
    assert len(history) == 1, "початкову історію не можна змінювати"
    assert [m["role"] for m in new] == ["user", "assistant", "user"]
    assert new[1]["content"] is content
    result = new[2]["content"][0]
    assert result["type"] == "tool_result" and result["tool_use_id"] == "t9"
    assert result["is_error"] is True and "level: must be <= 4" in result["content"]
