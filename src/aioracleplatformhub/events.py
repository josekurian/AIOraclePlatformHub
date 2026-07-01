from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4


class JsonlEventStore:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, event_type: str, payload: dict[str, Any]) -> str:
        event_id = f"event-{uuid4().hex[:12]}"
        event = {
            "event_id": event_id,
            "event_type": event_type,
            "at": datetime.now(UTC).isoformat(),
            **payload,
        }
        with self.path.open("a", encoding="utf-8") as event_file:
            event_file.write(json.dumps(event, default=str, separators=(",", ":")) + "\n")
        return event_id

    def read_all(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]


class EventBus(JsonlEventStore):
    def __init__(self, path: Path | str = "data/events/bus.jsonl") -> None:
        super().__init__(path)


class DeadLetterQueue(JsonlEventStore):
    def __init__(self, path: Path | str = "data/events/dead-letter.jsonl") -> None:
        super().__init__(path)
