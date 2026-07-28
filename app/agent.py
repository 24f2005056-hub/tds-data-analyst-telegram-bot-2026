import json
from typing import Any

from openai import AsyncOpenAI

from .json_utils import extract_json_object


SYSTEM_PROMPT = """You are a data-analysis agent answering Telegram grading questions.

The latest user message is the question to answer. Earlier messages are context only.
Use the web_search tool for public facts, datasets, MOSPI references, and current public data.
Use the python tool for arithmetic, tabular parsing, statistics, joins, sorting, filtering,
and any calculation where code reduces error.

Return exactly one JSON object with a single key named "answer".
The value of "answer" must match the answer shape requested by the latest message.
For example, if the message asks for {"state": "<state name>"}, return:
{"answer":{"state":"Assam"}}

Do not include log_url. The application adds log_url after validation.
Do not include prose, markdown, citations, or explanations in the final text.
Prefer primary/public data sources and exact numeric computation over memory.
If the data is embedded in the messages, use that data rather than searching.
"""


class DataAnalystAgent:
    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def answer(self, messages: list[str]) -> tuple[dict[str, Any], dict[str, Any]]:
        input_items = [{"role": "developer", "content": SYSTEM_PROMPT}]
        input_items.extend({"role": "user", "content": message} for message in messages)

        response = await self.client.responses.create(
            model=self.model,
            instructions=SYSTEM_PROMPT,
            input=input_items,
            reasoning={"effort": "high"},
            tools=[
                {"type": "web_search", "search_context_size": "high"},
                {
                    "type": "code_interpreter",
                    "container": {"type": "auto", "memory_limit": "4g"},
                },
            ],
            tool_choice="auto",
            include=["web_search_call.action.sources"],
            text={"format": {"type": "json_object"}},
        )

        raw_text = response.output_text
        parsed = extract_json_object(raw_text)
        if "answer" not in parsed or not isinstance(parsed, dict):
            raise ValueError(f"model JSON did not contain an answer key: {raw_text}")

        meta = {
            "model": self.model,
            "response_id": getattr(response, "id", None),
            "status": getattr(response, "status", None),
            "raw_output_text": raw_text,
            "sources": _extract_sources(response),
            "tool_calls": _summarize_tool_calls(response),
        }
        return parsed["answer"], meta


def _extract_sources(response: Any) -> list[dict[str, Any]]:
    sources: list[dict[str, Any]] = []
    for item in getattr(response, "output", []) or []:
        action = getattr(item, "action", None)
        for source in getattr(action, "sources", []) or []:
            if hasattr(source, "model_dump"):
                sources.append(source.model_dump())
            elif isinstance(source, dict):
                sources.append(source)
            else:
                sources.append({"value": str(source)})
    return sources


def _summarize_tool_calls(response: Any) -> list[dict[str, Any]]:
    calls: list[dict[str, Any]] = []
    for item in getattr(response, "output", []) or []:
        item_type = getattr(item, "type", None)
        if item_type and item_type != "message":
            entry = {"type": item_type, "id": getattr(item, "id", None)}
            status = getattr(item, "status", None)
            if status:
                entry["status"] = status
            action = getattr(item, "action", None)
            if action is not None:
                entry["action"] = _safe_jsonable(action)
            calls.append(entry)
    return calls


def _safe_jsonable(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return value.model_dump()
    try:
        json.dumps(value)
        return value
    except TypeError:
        return str(value)
