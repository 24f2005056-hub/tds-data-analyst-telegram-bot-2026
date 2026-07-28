import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class JsonlRunLog:
    def __init__(self, path: str, public_base_url: str) -> None:
        self.path = Path(path)
        self.public_base_url = public_base_url.rstrip("/")
        self._lock = asyncio.Lock()

    @property
    def url(self) -> str:
        return f"{self.public_base_url}/logs/run.jsonl"

    async def append(self, record: dict[str, Any]) -> None:
        record = {
            "ts": datetime.now(timezone.utc).isoformat(),
            **record,
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(record, ensure_ascii=False, default=str)
        async with self._lock:
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(line + "\n")

    def ensure_exists(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)
