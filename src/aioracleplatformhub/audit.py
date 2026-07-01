from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


class AuditEventStore:
    def __init__(self, path: Path | str = "data/audit/events.jsonl") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, event: dict[str, Any]) -> str:
        event_id = f"audit-event-{datetime.now(UTC).strftime('%Y%m%d%H%M%S%f')}"
        payload = {"event_id": event_id, "at": datetime.now(UTC).isoformat(), **event}
        with self.path.open("a", encoding="utf-8") as audit_file:
            audit_file.write(json.dumps(payload, default=str, separators=(",", ":")) + "\n")
        return event_id

    def read_all(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]
