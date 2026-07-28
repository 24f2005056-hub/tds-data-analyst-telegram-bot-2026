from contextlib import asynccontextmanager
from collections import defaultdict, deque
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response

from .agent import DataAnalystAgent
from .config import get_settings
from .json_utils import format_reply
from .run_log import JsonlRunLog
from .telegram_api import TelegramApi

settings = get_settings()
run_log = JsonlRunLog(settings.log_path, settings.public_base_url)
telegram = TelegramApi(settings.telegram_bot_token)
agent = DataAnalystAgent(settings.openai_api_key, settings.openai_model) if settings.openai_api_key else None
history: defaultdict[int, deque[str]] = defaultdict(lambda: deque(maxlen=settings.max_history_messages))


@asynccontextmanager
async def lifespan(_: FastAPI):
    run_log.ensure_exists()
    yield


app = FastAPI(title="Telegram Data Analyst Bot", version="1.0.0", lifespan=lifespan)


@app.get("/")
async def health() -> dict[str, str]:
    return {"status": "ok", "log_url": run_log.url}


@app.get("/logs/run.jsonl", response_model=None)
async def logs() -> Response:
    run_log.ensure_exists()
    if not run_log.path.exists():
        return PlainTextResponse("", media_type="application/jsonl")
    return FileResponse(run_log.path, media_type="application/jsonl", filename="run.jsonl")


@app.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> JSONResponse:
    if settings.webhook_secret and x_telegram_bot_api_secret_token != settings.webhook_secret:
        raise HTTPException(status_code=401, detail="invalid webhook secret")

    update = await request.json()
    message = update.get("message") or update.get("edited_message")
    if not message or "text" not in message:
        return JSONResponse({"ok": True, "ignored": True})

    chat_id = int(message["chat"]["id"])
    text = str(message["text"])
    history[chat_id].append(text)

    record: dict[str, Any] = {
        "telegram_update_id": update.get("update_id"),
        "chat_id": chat_id,
        "message_id": message.get("message_id"),
        "input": text,
        "history": list(history[chat_id]),
        "contract": settings.reply_contract,
    }

    try:
        if agent is None:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        answer, meta = await agent.answer(list(history[chat_id]))
        reply = format_reply(answer, run_log.url, settings.reply_contract)
        record.update({"status": "ok", "answer": answer, "reply": reply, "agent": meta})
    except Exception as exc:
        answer = {"error": "analysis_failed"}
        reply = format_reply(answer, run_log.url, settings.reply_contract)
        record.update({"status": "error", "error": f"{type(exc).__name__}: {exc}", "reply": reply})

    await run_log.append(record)
    await telegram.send_message(chat_id, reply)
    return JSONResponse({"ok": True})
