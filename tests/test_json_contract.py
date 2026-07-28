import json

import pytest

from app.json_utils import extract_json_object, format_reply


def test_wrapped_reply_is_exact_single_json_object() -> None:
    reply = format_reply({"state": "Assam"}, "https://example.test/logs/run.jsonl", "wrapped")
    parsed = json.loads(reply)
    assert parsed == {
        "answer": {"state": "Assam"},
        "log_url": "https://example.test/logs/run.jsonl",
    }
    assert "\n" not in reply


def test_answer_only_contract_for_public_grader() -> None:
    assert format_reply({"state": "Assam"}, "https://example.test/logs/run.jsonl", "answer_only") == '{"state":"Assam"}'


def test_wrapped_reply_allows_non_object_answer_shapes() -> None:
    reply = format_reply([1, 2, 3], "https://example.test/logs/run.jsonl", "wrapped")
    assert json.loads(reply)["answer"] == [1, 2, 3]


def test_extract_json_object_from_noisy_model_output() -> None:
    assert extract_json_object('```json\n{"answer":{"value":42}}\n```') == {"answer": {"value": 42}}


def test_extract_json_object_rejects_arrays() -> None:
    with pytest.raises(ValueError):
        extract_json_object("[1, 2, 3]")


def test_fastapi_app_imports_without_credentials() -> None:
    from app.main import app

    assert app.title == "Telegram Data Analyst Bot"
