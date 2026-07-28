import json
from typing import Any


def dumps_compact(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def extract_json_object(text: str) -> dict[str, Any]:
    stripped = text.strip()
    try:
        parsed = json.loads(stripped)
    except json.JSONDecodeError:
        parsed = _parse_first_balanced_object(stripped)
    if not isinstance(parsed, dict):
        raise ValueError("model output was valid JSON but not an object")
    return parsed


def _parse_first_balanced_object(text: str) -> Any:
    start = text.find("{")
    if start < 0:
        raise ValueError("no JSON object found")

    depth = 0
    in_string = False
    escape = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
            continue

        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return json.loads(text[start : index + 1])

    raise ValueError("unterminated JSON object")


def format_reply(answer: Any, log_url: str, contract: str) -> str:
    if contract == "answer_only":
        payload: Any = answer
    else:
        payload = {"answer": answer, "log_url": log_url}
    return dumps_compact(payload)
