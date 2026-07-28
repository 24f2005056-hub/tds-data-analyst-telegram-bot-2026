import os
import sys

import httpx
from dotenv import load_dotenv


def main() -> None:
    load_dotenv()
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    base_url = os.environ.get("PUBLIC_BASE_URL", "").rstrip("/")
    secret = os.environ.get("WEBHOOK_SECRET", "")
    if not token or not base_url:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN and PUBLIC_BASE_URL first")

    payload = {
        "url": f"{base_url}/telegram/webhook",
        "drop_pending_updates": True,
    }
    if secret:
        payload["secret_token"] = secret

    response = httpx.post(f"https://api.telegram.org/bot{token}/setWebhook", json=payload, timeout=30)
    print(response.text)
    if response.status_code >= 400 or not response.json().get("ok"):
        sys.exit(1)


if __name__ == "__main__":
    main()
