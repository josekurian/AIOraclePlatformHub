from __future__ import annotations

import hashlib
import json
from threading import RLock
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from .contracts import HubRequest, HubResponse, RequestStatus, WorkflowRecord, WorkflowType


class IdempotencyConflictError(ValueError):
    def __init__(self, idempotency_key: str, workflow_id: str) -> None:
        super().__init__(f"Idempotency key {idempotency_key} already belongs to a different request.")
        self.idempotency_key = idempotency_key
        self.workflow_id = workflow_id


class WorkflowStore:
    def __init__(self, root: Path | str = "data/workflows") -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._records: dict[str, WorkflowRecord] = {}
        self._idempotency_index: dict[str, str] = {}
        self._sorted_records_cache: list[WorkflowRecord] | None = None
        self._lock = RLock()
        self._load_existing()

    def create(self, request: HubRequest, workflow_type: WorkflowType) -> WorkflowRecord:
        with self._lock:
            fingerprint = request_fingerprint(request, workflow_type)
            if request.idempotency_key and request.idempotency_key in self._idempotency_index:
                existing = self._records[self._idempotency_index[request.idempotency_key]]
                if existing.request_fingerprint and existing.request_fingerprint != fingerprint:
                    raise IdempotencyConflictError(request.idempotency_key, existing.workflow_id)
                if not existing.request_fingerprint:
                    existing.request_fingerprint = fingerprint
                    self._persist(existing)
                return existing

            workflow_id = f"workflow-{uuid4().hex[:12]}"
            record = WorkflowRecord(
                workflow_id=workflow_id,
                request_id=request.request_id,
                request_fingerprint=fingerprint,
                workflow_type=workflow_type,
                status=RequestStatus.FAILED,
                request=request,
            )
            self._records[workflow_id] = record
            if request.idempotency_key:
                self._idempotency_index[request.idempotency_key] = workflow_id
            self._persist(record)
            return record

    def append_event(self, workflow_id: str, event: dict) -> None:
        with self._lock:
            record = self._records[workflow_id]
            now = datetime.now(UTC)
            record.events.append({"at": now.isoformat(), **event})
            record.updated_at = now
            self._persist(record)

    def complete(self, workflow_id: str, status: RequestStatus, response: HubResponse) -> WorkflowRecord:
        with self._lock:
            record = self._records[workflow_id]
            record.status = status
            record.response = response
            record.updated_at = datetime.now(UTC)
            self._persist(record)
            return record

    def get(self, workflow_id: str) -> WorkflowRecord | None:
        with self._lock:
            return self._records.get(workflow_id)

    def get_for_tenant(self, workflow_id: str, tenant_id: str) -> WorkflowRecord | None:
        record = self.get(workflow_id)
        if not record or record.request.tenant.customer_id != tenant_id:
            return None
        return record

    def list(self) -> list[WorkflowRecord]:
        with self._lock:
            if self._sorted_records_cache is None:
                self._sorted_records_cache = sorted(self._records.values(), key=lambda record: record.created_at, reverse=True)
            return list(self._sorted_records_cache)

    def _load_existing(self) -> None:
        for path in self.root.glob("*.json"):
            record = WorkflowRecord.model_validate_json(path.read_text(encoding="utf-8"))
            self._records[record.workflow_id] = record
            if record.request.idempotency_key:
                self._idempotency_index[record.request.idempotency_key] = record.workflow_id
        self._sorted_records_cache = None

    def _persist(self, record: WorkflowRecord) -> None:
        path = self.root / f"{record.workflow_id}.json"
        self._sorted_records_cache = None
        path.write_text(
            json.dumps(record.model_dump(mode="json"), sort_keys=True, separators=(",", ":")) + "\n",
            encoding="utf-8",
        )


def request_fingerprint(request: HubRequest, workflow_type: WorkflowType) -> str:
    comparable = request.model_dump(mode="json", exclude={"request_id"})
    comparable["workflow_type"] = workflow_type.value
    encoded = json.dumps(comparable, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
