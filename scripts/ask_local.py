import asyncio
import os
import sys

from dotenv import load_dotenv

from app.agent import DataAnalystAgent
from app.json_utils import format_reply


async def main() -> None:
    load_dotenv()
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        raise SystemExit("Usage: python scripts/ask_local.py \"question text\"")
    agent = DataAnalystAgent(os.environ["OPENAI_API_KEY"], os.environ.get("OPENAI_MODEL", "gpt-5.6-sol"))
    answer, meta = await agent.answer([question])
    log_url = os.environ.get("PUBLIC_BASE_URL", "http://localhost:8000").rstrip("/") + "/logs/run.jsonl"
    print(format_reply(answer, log_url, os.environ.get("REPLY_CONTRACT", "wrapped")))
    if meta.get("sources"):
        print("sources:", meta["sources"], file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
