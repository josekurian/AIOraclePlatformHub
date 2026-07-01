from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from .audit import AuditEventStore
from .events import DeadLetterQueue, EventBus
from .store import WorkflowStore


@dataclass(frozen=True)
class StorageBundle:
    workflow_store: Any
    audit_store: Any
    event_bus: Any
    dead_letter_queue: Any
    backend: str


def build_storage_from_env() -> StorageBundle:
    database_url = os.getenv("AIORACLE_POSTGRES_DSN") or os.getenv("DATABASE_URL")
    if database_url:
        from .postgres import (
            PostgresAuditEventStore,
            PostgresConnectionFactory,
            PostgresDeadLetterQueue,
            PostgresEventBus,
            PostgresWorkflowStore,
        )

        connection_factory = PostgresConnectionFactory(
            database_url,
            init_schema=os.getenv("AIORACLE_POSTGRES_INIT_SCHEMA", "true").lower() != "false",
        )
        return StorageBundle(
            workflow_store=PostgresWorkflowStore(connection_factory),
            audit_store=PostgresAuditEventStore(connection_factory),
            event_bus=PostgresEventBus(connection_factory),
            dead_letter_queue=PostgresDeadLetterQueue(connection_factory),
            backend="postgres",
        )

    return StorageBundle(
        workflow_store=WorkflowStore(),
        audit_store=AuditEventStore(),
        event_bus=EventBus(),
        dead_letter_queue=DeadLetterQueue(),
        backend="file",
    )
