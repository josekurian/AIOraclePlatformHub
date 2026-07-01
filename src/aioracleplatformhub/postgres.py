from __future__ import annotations

import json
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any, Iterator
from uuid import uuid4

from .contracts import HubRequest, HubResponse, RequestStatus, WorkflowRecord, WorkflowType
from .store import IdempotencyConflictError, request_fingerprint


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS workflow_records (
    workflow_id TEXT PRIMARY KEY,
    request_id TEXT NOT NULL,
    idempotency_key TEXT UNIQUE,
    request_fingerprint TEXT NOT NULL,
    workflow_type TEXT NOT NULL,
    status TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    record_json JSONB NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_workflow_records_created_at
    ON workflow_records (created_at DESC);

CREATE INDEX IF NOT EXISTS idx_workflow_records_tenant_id
    ON workflow_records (tenant_id);

CREATE TABLE IF NOT EXISTS audit_events (
    event_id TEXT PRIMARY KEY,
    at TIMESTAMPTZ NOT NULL,
    tenant_id TEXT,
    workflow_id TEXT,
    request_id TEXT,
    event_type TEXT,
    event_json JSONB NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_events_at
    ON audit_events (at);

CREATE TABLE IF NOT EXISTS event_records (
    event_id TEXT PRIMARY KEY,
    stream TEXT NOT NULL,
    event_type TEXT NOT NULL,
    at TIMESTAMPTZ NOT NULL,
    workflow_id TEXT,
    request_id TEXT,
    event_json JSONB NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_event_records_stream_at
    ON event_records (stream, at);
"""


def _load_psycopg() -> Any:
    try:
        import psycopg
        from psycopg.rows import dict_row
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Postgres storage requires the optional dependency: python3 -m pip install -e '.[postgres]'."
        ) from exc
    return psycopg, dict_row


class PostgresConnectionFactory:
    def __init__(self, dsn: str, *, init_schema: bool = True) -> None:
        self.dsn = dsn
        self.psycopg, self.dict_row = _load_psycopg()
        if init_schema:
            self.initialize_schema()

    @contextmanager
    def connection(self) -> Iterator[Any]:
        with self.psycopg.connect(self.dsn, row_factory=self.dict_row) as conn:
            yield conn

    def initialize_schema(self) -> None:
        with self.connection() as conn:
            conn.execute(SCHEMA_SQL)


class PostgresWorkflowStore:
    def __init__(self, connection_factory: PostgresConnectionFactory) -> None:
        self.connection_factory = connection_factory

    def create(self, request: HubRequest, workflow_type: WorkflowType) -> WorkflowRecord:
        fingerprint = request_fingerprint(request, workflow_type)
        with self.connection_factory.connection() as conn:
            if request.idempotency_key:
                existing_row = conn.execute(
                    "SELECT record_json FROM workflow_records WHERE idempotency_key = %s FOR UPDATE",
                    (request.idempotency_key,),
                ).fetchone()
                if existing_row:
                    existing = WorkflowRecord.model_validate(existing_row["record_json"])
                    if existing.request_fingerprint and existing.request_fingerprint != fingerprint:
                        raise IdempotencyConflictError(request.idempotency_key, existing.workflow_id)
                    if not existing.request_fingerprint:
                        existing.request_fingerprint = fingerprint
                        self._upsert_record(conn, existing)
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
            self._upsert_record(conn, record)
            return record

    def append_event(self, workflow_id: str, event: dict[str, Any]) -> None:
        with self.connection_factory.connection() as conn:
            row = conn.execute(
                "SELECT record_json FROM workflow_records WHERE workflow_id = %s FOR UPDATE",
                (workflow_id,),
            ).fetchone()
            if not row:
                raise KeyError(workflow_id)
            record = WorkflowRecord.model_validate(row["record_json"])
            now = datetime.now(UTC)
            record.events.append({"at": now.isoformat(), **event})
            record.updated_at = now
            self._upsert_record(conn, record)

    def complete(self, workflow_id: str, status: RequestStatus, response: HubResponse) -> WorkflowRecord:
        with self.connection_factory.connection() as conn:
            row = conn.execute(
                "SELECT record_json FROM workflow_records WHERE workflow_id = %s FOR UPDATE",
                (workflow_id,),
            ).fetchone()
            if not row:
                raise KeyError(workflow_id)
            record = WorkflowRecord.model_validate(row["record_json"])
            record.status = status
            record.response = response
            record.updated_at = datetime.now(UTC)
            self._upsert_record(conn, record)
            return record

    def get(self, workflow_id: str) -> WorkflowRecord | None:
        with self.connection_factory.connection() as conn:
            row = conn.execute("SELECT record_json FROM workflow_records WHERE workflow_id = %s", (workflow_id,)).fetchone()
        return WorkflowRecord.model_validate(row["record_json"]) if row else None

    def get_for_tenant(self, workflow_id: str, tenant_id: str) -> WorkflowRecord | None:
        with self.connection_factory.connection() as conn:
            row = conn.execute(
                "SELECT record_json FROM workflow_records WHERE workflow_id = %s AND tenant_id = %s",
                (workflow_id, tenant_id),
            ).fetchone()
        return WorkflowRecord.model_validate(row["record_json"]) if row else None

    def list(self) -> list[WorkflowRecord]:
        with self.connection_factory.connection() as conn:
            rows = conn.execute("SELECT record_json FROM workflow_records ORDER BY created_at DESC").fetchall()
        return [WorkflowRecord.model_validate(row["record_json"]) for row in rows]

    def _upsert_record(self, conn: Any, record: WorkflowRecord) -> None:
        payload = record.model_dump(mode="json")
        conn.execute(
            """
            INSERT INTO workflow_records (
                workflow_id, request_id, idempotency_key, request_fingerprint, workflow_type,
                status, tenant_id, created_at, updated_at, record_json
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)
            ON CONFLICT (workflow_id) DO UPDATE SET
                request_fingerprint = EXCLUDED.request_fingerprint,
                status = EXCLUDED.status,
                updated_at = EXCLUDED.updated_at,
                record_json = EXCLUDED.record_json
            """,
            (
                record.workflow_id,
                record.request_id,
                record.request.idempotency_key,
                record.request_fingerprint,
                record.workflow_type.value,
                record.status.value,
                record.request.tenant.customer_id,
                record.created_at,
                record.updated_at,
                json.dumps(payload, separators=(",", ":")),
            ),
        )


class PostgresAuditEventStore:
    def __init__(self, connection_factory: PostgresConnectionFactory) -> None:
        self.connection_factory = connection_factory

    def append(self, event: dict[str, Any]) -> str:
        now = datetime.now(UTC)
        event_id = f"audit-event-{now.strftime('%Y%m%d%H%M%S%f')}"
        payload = {"event_id": event_id, "at": now.isoformat(), **event}
        with self.connection_factory.connection() as conn:
            conn.execute(
                """
                INSERT INTO audit_events (event_id, at, tenant_id, workflow_id, request_id, event_type, event_json)
                VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
                """,
                (
                    event_id,
                    now,
                    event.get("tenant_id"),
                    event.get("workflow_id"),
                    event.get("request_id"),
                    event.get("event_type"),
                    json.dumps(payload, default=str, separators=(",", ":")),
                ),
            )
        return event_id

    def read_all(self) -> list[dict[str, Any]]:
        with self.connection_factory.connection() as conn:
            rows = conn.execute("SELECT event_json FROM audit_events ORDER BY at").fetchall()
        return [row["event_json"] for row in rows]


class PostgresEventStore:
    def __init__(self, connection_factory: PostgresConnectionFactory, stream: str) -> None:
        self.connection_factory = connection_factory
        self.stream = stream

    def append(self, event_type: str, payload: dict[str, Any]) -> str:
        event_id = f"event-{uuid4().hex[:12]}"
        now = datetime.now(UTC)
        event = {
            "event_id": event_id,
            "event_type": event_type,
            "at": now.isoformat(),
            **payload,
        }
        with self.connection_factory.connection() as conn:
            conn.execute(
                """
                INSERT INTO event_records (event_id, stream, event_type, at, workflow_id, request_id, event_json)
                VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
                """,
                (
                    event_id,
                    self.stream,
                    event_type,
                    now,
                    payload.get("workflow_id"),
                    payload.get("request_id"),
                    json.dumps(event, default=str, separators=(",", ":")),
                ),
            )
        return event_id

    def read_all(self) -> list[dict[str, Any]]:
        with self.connection_factory.connection() as conn:
            rows = conn.execute(
                "SELECT event_json FROM event_records WHERE stream = %s ORDER BY at",
                (self.stream,),
            ).fetchall()
        return [row["event_json"] for row in rows]


class PostgresEventBus(PostgresEventStore):
    def __init__(self, connection_factory: PostgresConnectionFactory) -> None:
        super().__init__(connection_factory, "event_bus")


class PostgresDeadLetterQueue(PostgresEventStore):
    def __init__(self, connection_factory: PostgresConnectionFactory) -> None:
        super().__init__(connection_factory, "dead_letter")
