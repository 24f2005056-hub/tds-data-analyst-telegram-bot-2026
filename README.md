# Telegram Data Analyst Bot

Deployable FastAPI webhook bot for the TDS Project 1 data-analyst Telegram bot task.

The default reply contract matches the assignment screenshot:

```json
{"answer":{"state":"Assam"},"log_url":"https://your-host/logs/run.jsonl"}
```

Set `REPLY_CONTRACT=answer_only` only when testing against the older public grader repo, whose README currently expects just the inner answer object.

## What It Does

- Receives Telegram text messages at `/telegram/webhook`.
- Keeps short per-chat context for multi-turn questions.
- Uses the OpenAI Responses API with hosted `web_search` and `code_interpreter`.
- Forces a single JSON object reply through JSON mode plus local parsing.
- Publishes a wget-able JSONL run log at `/logs/run.jsonl`.

## Environment

Copy `.env.example` to `.env` and fill:

```bash
TELEGRAM_BOT_TOKEN=...
OPENAI_API_KEY=...
PUBLIC_BASE_URL=https://your-deployed-host
WEBHOOK_SECRET=some-long-random-string
```

`OPENAI_MODEL` defaults to `gpt-5.6-sol`. Override it if your API project has a different approved model.

## Run Locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

For local Telegram webhook testing, expose the server with a tunnel and set `PUBLIC_BASE_URL` to the tunnel URL.

## Deploy

1. Push this folder to a public GitHub repository.
2. Deploy it as a web service on Render/Railway/Fly/etc.
3. Add the environment variables above.
4. Set the Telegram webhook:

```bash
python scripts/set_webhook.py
```

5. Open `https://your-host/logs/run.jsonl` and verify it is public.
6. Message your bot in Telegram and verify the reply is exactly one JSON object.

## Public Grader Test

The public test pipeline is:

```bash
git clone https://github.com/Jivraj-18/tds-p1-t2-2026-telegram-bot.git grader
```

Its checked-in README and `grade.py` currently compare the final reply directly to the expected answer object, not to the screenshot's `{"answer": ..., "log_url": ...}` wrapper. To run that older local test, temporarily deploy with:

```bash
REPLY_CONTRACT=answer_only
```

For submission, switch back to:

```bash
REPLY_CONTRACT=wrapped
```

## Local Agent Smoke Test

This bypasses Telegram but uses the same OpenAI agent:

```bash
python scripts/ask_local.py "Reply with ONLY {\"sum\": <number>}. What is 12 + 30?"
```

## Notes

- The run log intentionally excludes secrets and includes inputs, reply, tool-call summaries, model id, and web sources.
- The app returns `{"answer":{"error":"analysis_failed"},"log_url":"..."}` if the model/API path fails, preserving the JSON-only contract.
